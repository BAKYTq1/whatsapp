"""
WhatsApp-бот для учеников.

Что делает:
  1. По расписанию (по умолчанию Пн/Ср/Пт в 19:00) пишет каждому ученику
     из students.csv: «Привет, <имя>! Как идёт учёба? ...»
  2. Когда ученик отвечает — пересылает ответ учителю в WhatsApp.
  3. Если задан GEMINI_API_KEY (бесплатно) или ANTHROPIC_API_KEY — сам отвечает
     ученикам на вопросы по курсу и присылает учителю копию вопроса и ответа.

Работает через официальный WhatsApp Cloud API (Meta).
"""

import csv
import hashlib
import hmac
import logging
import os
import re
import threading
import time
from collections import OrderedDict, defaultdict, deque

import requests
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from dotenv import load_dotenv
from flask import Flask, abort, request

from faq import RUDE_ANSWER, find_answer, is_rude, is_teacher_question

load_dotenv()

# ---------- Настройки (берутся из файла .env) ----------
TOKEN = os.environ["WHATSAPP_TOKEN"]                 # постоянный токен из Meta
PHONE_NUMBER_ID = os.environ["PHONE_NUMBER_ID"]      # ID номера бота в Meta
VERIFY_TOKEN = os.environ.get("VERIFY_TOKEN", "").strip()   # ваш секрет: для webhook и ссылки /send
APP_SECRET = os.environ.get("APP_SECRET", "").strip()       # App secret из Meta: проверка, что webhook прислала Meta
WEAK_TOKENS = {"", "moi-sekret-123"}                        # пустой или из примера — /send с ним не работает
TEACHER_PHONE = os.environ["TEACHER_PHONE"]          # ваш номер, например 996555123456

TEMPLATE_STUDENT = os.environ.get("TEMPLATE_STUDENT", "okuu_tekshiruu")
TEMPLATE_FORWARD = os.environ.get("TEMPLATE_FORWARD", "otvet_uchenika")
STUDENT_LANG = os.environ.get("STUDENT_LANG", "ky_KG")   # язык шаблона для учеников
TEACHER_LANG = os.environ.get("TEACHER_LANG", "ru")      # язык шаблона пересылки вам

SEND_DAYS = os.environ.get("SEND_DAYS", "mon,wed,fri")
SEND_HOUR = int(os.environ.get("SEND_HOUR", "19"))
SEND_MINUTE = int(os.environ.get("SEND_MINUTE", "0"))
TIMEZONE = os.environ.get("TIMEZONE", "Asia/Bishkek")

STUDENTS_FILE = os.environ.get("STUDENTS_FILE", "students.csv")

# ---------- ИИ-помощник (Claude) ----------
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "").strip()
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()       # бесплатный ключ из Google AI Studio
AI_ENABLED = bool(GEMINI_API_KEY or ANTHROPIC_API_KEY)
# Режим ответов ученикам: "rules" — только if/else из faq.py, "ai" — ИИ (а если он сломался — if/else),
# "off" — бот не отвечает, только пересылает вам. По умолчанию: ai, если есть ключ, иначе rules.
REPLY_MODE = (os.environ.get("REPLY_MODE") or ("ai" if AI_ENABLED else "rules")).strip().lower()
AI_MODEL = os.environ.get("AI_MODEL") or ("gemini-flash-latest" if GEMINI_API_KEY else "claude-haiku-5-5")
AI_DAILY_LIMIT = int(os.environ.get("AI_DAILY_LIMIT", "20"))   # ответов ИИ на ученика в день
COURSE_INFO = os.environ.get(
    "COURSE_INFO",
    "Курс программирования в Okurmen Academy: HTML, CSS, JavaScript, Git, основы веб-разработки.",
)
SYSTEM_PROMPT = f"""Ты — помощник преподавателя в учебном центре Okurmen Academy. Ты общаешься с учениками в WhatsApp.

О курсе: {COURSE_INFO}

Правила:
- Отвечай на том языке, на котором пишет ученик (кыргызский или русский). Если непонятно — по-кыргызски.
- Отвечай коротко и просто, как хороший учитель новичку: обычно 2–6 предложений. Это WhatsApp, длинных статей не пиши.
- Код показывай короткими кусками. Заголовки и таблицы Markdown не используй: WhatsApp их не показывает. Можно *жирный* и ```код```.
- Объясняй и наводи на решение, а не делай домашнее задание целиком за ученика.
- Если ученик просто рассказывает, как дела («жакшы», «всё хорошо»), коротко и тепло ответь и предложи задать вопрос, если он есть.
- Если вопрос не про учёбу и не про программирование — вежливо скажи, что помогаешь только по курсу.
- Если не уверен в ответе, или вопрос про оценки, оплату, расписание, пропуски или личную проблему — не выдумывай: скажи, что передашь вопрос преподавателю и он ответит сам.
- Никогда не выдумывай факты о курсе, датах и ценах."""
# Если в ответе ИИ упомянут учитель («мугалимге жөнөтөм», «передам преподавателю») — ставим вам ❗
TEACHER_MENTION = re.compile(r"мугалим|преподавател|учител", re.IGNORECASE)
API_URL = f"https://graph.facebook.com/v23.0/{PHONE_NUMBER_ID}/messages"

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
log = logging.getLogger("bot")
app = Flask(__name__)


# ---------- Ученики ----------
def normalize_phone(phone: str) -> str:
    """'+996 (555) 12-34-56' -> '996555123456'"""
    return re.sub(r"\D", "", phone)


def load_students() -> dict:
    """Список учеников -> {телефон: имя}.

    Берётся из переменной STUDENTS (формат: «Айбек:996555111111; Нурай:996700222222»),
    а если её нет — из файла students.csv (колонки: name,phone).
    """
    students = {}
    env_list = os.environ.get("STUDENTS", "").strip()
    if env_list:
        for item in re.split(r"[;\n]", env_list):
            if ":" in item:
                name, phone = item.rsplit(":", 1)
                if name.strip() and normalize_phone(phone):
                    students[normalize_phone(phone)] = name.strip()
        return students
    if not os.path.exists(STUDENTS_FILE):
        return students
    with open(STUDENTS_FILE, encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            name = (row.get("name") or "").strip()
            phone = normalize_phone(row.get("phone") or "")
            if name and phone:
                students[phone] = name
    return students


# ---------- Отправка сообщений ----------
def _post(payload: dict) -> dict:
    r = requests.post(
        API_URL,
        headers={"Authorization": f"Bearer {TOKEN}"},
        json={"messaging_product": "whatsapp", **payload},
        timeout=30,
    )
    data = r.json()
    if r.status_code != 200:
        raise RuntimeError(data)
    return data


def send_template(to: str, template: str, params: list, lang: str) -> dict:
    return _post({
        "to": to,
        "type": "template",
        "template": {
            "name": template,
            "language": {"code": lang},
            "components": [{
                "type": "body",
                "parameters": [{"type": "text", "text": p} for p in params],
            }],
        },
    })


def send_text(to: str, text: str) -> dict:
    return _post({"to": to, "type": "text", "text": {"body": text}})


def clean_for_template(text: str, limit: int = 900) -> str:
    """В параметрах шаблона нельзя переносы строк и много пробелов подряд."""
    text = re.sub(r"\s+", " ", text).strip()
    return text[:limit] or "(пусто)"


# ---------- Рассылка по расписанию ----------
_broadcast_lock = threading.Lock()   # две рассылки одновременно = каждый ученик получит сообщение дважды


def send_checkin_to_all():
    """Возвращает (отправлено, всего) или None, если другая рассылка ещё идёт."""
    if not _broadcast_lock.acquire(blocking=False):
        log.warning("Рассылка уже идёт — повторный запуск пропущен")
        return None
    try:
        students = load_students()
        log.info("Рассылка: %d учеников", len(students))
        ok = 0
        for phone, name in students.items():
            try:
                send_template(phone, TEMPLATE_STUDENT, [name], STUDENT_LANG)
                ok += 1
            except Exception as e:  # noqa: BLE001
                log.error("Не удалось отправить %s (%s): %s", name, phone, e)
        log.info("Отправлено: %d из %d", ok, len(students))
        return ok, len(students)
    finally:
        _broadcast_lock.release()


def handle_teacher_message(msg: dict):
    text = msg["text"]["body"].strip().lower() if msg.get("type") == "text" else ""
    if text == "/рассылка":
        result = send_checkin_to_all()
        if result is None:
            send_text(TEACHER_PHONE, "⏳ Рассылка уже идёт, дождитесь её окончания")
        else:
            send_text(TEACHER_PHONE, f"✅ Рассылка отправлена: {result[0]} из {result[1]}")


# ---------- Пересылка ответов учителю ----------
def forward_to_teacher(name: str, phone: str, text: str):
    full = f"📩 {name} (+{phone}):\n{text}"
    try:
        # Бесплатно/дешевле, если вы писали боту за последние 24 часа
        send_text(TEACHER_PHONE, full)
    except Exception:  # окно 24 часа закрыто — шлём через шаблон
        send_template(
            TEACHER_PHONE, TEMPLATE_FORWARD,
            [clean_for_template(f"{name} (+{phone})", 100), clean_for_template(text)],
            TEACHER_LANG,
        )


def describe_message(msg: dict) -> str:
    t = msg.get("type")
    if t == "text":
        return msg["text"]["body"]
    if t == "button":
        return msg["button"].get("text", "")
    if t == "interactive":
        inter = msg["interactive"]
        return (inter.get("button_reply") or inter.get("list_reply") or {}).get("title", "")
    return {
        "audio": "🎤 голосовое сообщение",
        "image": "🖼 фото",
        "video": "🎬 видео",
        "document": "📄 файл",
        "sticker": "стикер",
    }.get(t, f"[{t}]")


# ---------- ИИ-ответы ----------
_history = defaultdict(lambda: deque(maxlen=10))   # последние сообщения диалога с каждым учеником
_daily = {}                                        # {телефон: (дата, сколько ответов)}
_seen = OrderedDict()                              # id уже обработанных сообщений (WhatsApp может прислать повтор)
_lock = threading.Lock()


def already_seen(msg_id: str) -> bool:
    with _lock:
        if not msg_id or msg_id in _seen:
            return bool(msg_id)
        _seen[msg_id] = True
        while len(_seen) > 2000:
            _seen.popitem(last=False)
        return False


def ai_allowed(phone: str) -> bool:
    today = time.strftime("%Y-%m-%d")
    with _lock:
        day, count = _daily.get(phone, (today, 0))
        if day != today:
            count = 0
        if count >= AI_DAILY_LIMIT:
            return False
        _daily[phone] = (today, count + 1)
        return True


def _claude(messages: list) -> str:
    r = requests.post(
        "https://api.anthropic.com/v1/messages",
        headers={
            "x-api-key": ANTHROPIC_API_KEY,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        },
        json={"model": AI_MODEL, "max_tokens": 700, "system": SYSTEM_PROMPT, "messages": messages},
        timeout=60,
    )
    data = r.json()
    if r.status_code != 200:
        raise RuntimeError(data)
    return "".join(b.get("text", "") for b in data.get("content", []) if b.get("type") == "text").strip()


def _gemini(messages: list) -> str:
    r = requests.post(
        f"https://generativelanguage.googleapis.com/v1beta/models/{AI_MODEL}:generateContent",
        headers={"x-goog-api-key": GEMINI_API_KEY, "content-type": "application/json"},
        json={
            "system_instruction": {"parts": [{"text": SYSTEM_PROMPT}]},
            "contents": [
                {"role": "model" if m["role"] == "assistant" else "user", "parts": [{"text": m["content"]}]}
                for m in messages
            ],
            "generationConfig": {"maxOutputTokens": 2048},
        },
        timeout=60,
    )
    data = r.json()
    if r.status_code != 200:
        raise RuntimeError(data)
    parts = ((data.get("candidates") or [{}])[0].get("content") or {}).get("parts", [])
    return "".join(p.get("text", "") for p in parts if not p.get("thought")).strip()


def ask_ai(phone: str, name: str, text: str) -> str:
    hist = _history[phone]
    hist.append({"role": "user", "content": f"{name}: {text}"})
    messages = list(hist)
    while messages and messages[0]["role"] != "user":   # диалог должен начинаться с ученика
        messages.pop(0)
    try:
        answer = _gemini(messages) if GEMINI_API_KEY else _claude(messages)
    except Exception:
        hist.pop()
        raise
    if not answer:
        hist.pop()
        raise RuntimeError("пустой ответ ИИ")
    hist.append({"role": "assistant", "content": answer})
    return answer[:3500]


def handle_student_message(phone: str, name: str, msg: dict):
    text = describe_message(msg)
    log.info("Сообщение от %s: %s", name, text)

    if REPLY_MODE == "off":
        forward_to_teacher(name, phone, text)
        return

    if msg.get("type") != "text":
        send_text(phone, "Азырынча текст гана окуй алам 🙏 Суроону жазып жибериңизчи.\n"
                         "(Пока я понимаю только текст — напишите вопрос, пожалуйста.)")
        forward_to_teacher(name, phone, text)
        return

    if is_rude(text):
        # Грубость: ИИ не зовём, отвечаем спокойно и сразу сообщаем преподавателю
        log.info("Грубое сообщение от %s", name)
        send_text(phone, RUDE_ANSWER)
        forward_to_teacher(name, phone, f"{text}\n\n⚠️ Ученик грубит или ругается. Бот попросил писать вежливо.")
        return

    answer, source, need_teacher = None, "", False
    if REPLY_MODE == "ai" and AI_ENABLED:
        if not ai_allowed(phone):
            # Лимит — только на платный ИИ: ученик всё равно получит ответ по шаблону
            source = " (лимит ИИ на сегодня исчерпан)"
        else:
            try:
                answer, source = ask_ai(phone, name, text), "🤖 ИИ ответил"
                # ИИ по просьбе в SYSTEM_PROMPT говорит «передам преподавателю» — тогда тоже нужен ваш ответ
                need_teacher = is_teacher_question(text) or bool(TEACHER_MENTION.search(answer))
            except Exception as e:  # noqa: BLE001
                log.error("Ошибка ИИ для %s: %s — отвечаю по правилам", name, e)
    if answer is None:
        answer, need_teacher = find_answer(text)
        source = "📋 Бот ответил по шаблону" + source

    send_text(phone, answer)
    note = "\n\n❗ Нужен ваш ответ" if need_teacher else ""
    forward_to_teacher(name, phone, f"{text}\n\n{source}:\n{answer}{note}")


def safe(fn, *args):
    try:
        fn(*args)
    except Exception as e:  # noqa: BLE001
        log.error("Ошибка обработки: %s", e)


def run_in_background(fn, *args):
    """Долгую работу — в фоне, чтобы WhatsApp сразу получил «ok» и не слал повторы."""
    threading.Thread(target=safe, args=(fn, *args), daemon=True).start()


def same_secret(given: str, expected: str) -> bool:
    return hmac.compare_digest(given.encode(), expected.encode())


# ---------- Webhook (сюда WhatsApp присылает ответы) ----------
def signature_ok() -> bool:
    """Запрос точно от Meta: она подписывает тело запроса вашим App secret."""
    if not APP_SECRET:
        return True   # проверить нечем — при запуске в лог пишется предупреждение
    expected = "sha256=" + hmac.new(APP_SECRET.encode(), request.get_data(), hashlib.sha256).hexdigest()
    return same_secret(request.headers.get("X-Hub-Signature-256", ""), expected)


@app.get("/webhook")
def verify():
    if (VERIFY_TOKEN and request.args.get("hub.mode") == "subscribe"
            and same_secret(request.args.get("hub.verify_token", ""), VERIFY_TOKEN)):
        return request.args.get("hub.challenge", "")
    abort(403)


@app.post("/webhook")
def incoming():
    if not signature_ok():
        log.warning("Webhook: запрос без правильной подписи Meta — отклонён")
        abort(403)
    data = request.get_json(silent=True) or {}
    students = load_students()
    teacher = normalize_phone(TEACHER_PHONE)
    for entry in data.get("entry", []):
        for change in entry.get("changes", []):
            for msg in change.get("value", {}).get("messages", []):
                if already_seen(msg.get("id", "")):
                    continue   # WhatsApp прислал это сообщение повторно
                phone = normalize_phone(msg.get("from", ""))
                if phone == teacher:
                    run_in_background(handle_teacher_message, msg)
                elif phone in students:
                    run_in_background(handle_student_message, phone, students[phone], msg)
                else:
                    # Незнакомым номерам ИИ не отвечает — только пересылаем вам
                    run_in_background(forward_to_teacher, "Неизвестный номер", phone, describe_message(msg))
    return "ok"


@app.get("/")
def health():
    return f"Бот работает. Учеников: {len(load_students())}"


@app.route("/send", methods=["GET", "POST"])
def send_now():
    """Запустить рассылку из браузера или cron: /send?key=<VERIFY_TOKEN>"""
    if VERIFY_TOKEN in WEAK_TOKENS or not same_secret(request.values.get("key", ""), VERIFY_TOKEN):
        abort(403)
    if _broadcast_lock.locked():
        return "Рассылка уже идёт"
    # В фоне: при многих учениках gunicorn оборвал бы запрос через 30 секунд на середине рассылки
    run_in_background(send_checkin_to_all)
    return f"Рассылка запущена: {len(load_students())} учеников. Итог — в логах."


PRIVACY_HTML = """<!doctype html><html lang="ru"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Политика конфиденциальности — Okurmen Academy</title>
<style>body{font-family:system-ui,sans-serif;max-width:720px;margin:40px auto;padding:0 16px;line-height:1.6;color:#222}</style>
</head><body>
<h1>Политика конфиденциальности</h1>
<p>Okurmen Academy использует WhatsApp-бота, чтобы связываться со своими учениками,
узнавать, как проходит их учёба, и отвечать на вопросы по курсу с помощью искусственного интеллекта.</p>
<h2>Какие данные мы обрабатываем</h2>
<ul>
<li>Имя ученика и номер телефона WhatsApp, которые ученик сообщил учебному центру.</li>
<li>Сообщения, которые ученик отправляет боту в ответ.</li>
</ul>
<h2>Зачем</h2>
<p>Только для связи с учениками по вопросам обучения. Ответы учеников передаются их преподавателю.
Мы не продаём данные и не передаём их никому, кроме сервисов ниже, без которых бот не работает.</p>
<h2>Какие сервисы получают данные</h2>
<ul>
<li><b>Meta (WhatsApp)</b> — доставляет сообщения.</li>
<li><b>Google (Gemini)</b> — чтобы бот мог отвечать на вопросы по учёбе, текст сообщения ученика
и его имя передаются ИИ-сервису Google Gemini. Google может использовать эти данные для улучшения
своих сервисов, поэтому не пишите боту личную информацию: пароли, адреса, документы.</li>
<li><b>Render</b> — хостинг, на котором работает бот.</li>
</ul>
<h2>Хранение</h2>
<p>Бот не хранит переписку в базе данных: сообщения пересылаются преподавателю и остаются в WhatsApp.
Последние несколько сообщений диалога бот временно держит в памяти, чтобы понимать контекст вопроса;
они стираются при перезапуске сервера.</p>
<h2>Как отказаться и удалить данные</h2>
<p>Чтобы больше не получать сообщения или удалить свои данные, напишите об этом боту или преподавателю —
номер будет удалён из списка рассылки.</p>
<p>Контакт: """ + os.environ.get("CONTACT_EMAIL", "bsainaev@gmail.com") + """</p>
</body></html>"""


@app.get("/privacy")
def privacy():
    return PRIVACY_HTML


# ---------- Запуск ----------
scheduler = BackgroundScheduler(timezone=TIMEZONE)
if SEND_DAYS.strip().lower() in ("", "none", "off"):
    log.info("Встроенное расписание выключено (рассылку запускает /send)")
else:
    scheduler.add_job(
        send_checkin_to_all,
        CronTrigger(day_of_week=SEND_DAYS, hour=SEND_HOUR, minute=SEND_MINUTE, timezone=TIMEZONE),
    )
    log.info("Расписание: %s в %02d:%02d (%s)", SEND_DAYS, SEND_HOUR, SEND_MINUTE, TIMEZONE)
scheduler.start()
log.info("Режим ответов: %s%s", REPLY_MODE, f" ({AI_MODEL})" if REPLY_MODE == "ai" and AI_ENABLED else "")
if not APP_SECRET:
    log.warning("⚠️ APP_SECRET не задан: бот не может проверить, что сообщения прислала Meta. "
                "Любой, кто знает адрес бота, может от имени учителя запустить рассылку. "
                "Задайте APP_SECRET (Meta → ваше приложение → App settings → Basic → App secret).")
if VERIFY_TOKEN in WEAK_TOKENS:
    log.warning("⚠️ VERIFY_TOKEN пустой или из примера — запуск рассылки через /send отключён. "
                "Задайте свой длинный случайный VERIFY_TOKEN.")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8000)))
