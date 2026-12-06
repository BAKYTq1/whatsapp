"""
Тесты webhook и рассылки (bot.py). Сообщения в WhatsApp не отправляются:
подменяется только запрос к Meta (_post), всё остальное работает по-настоящему.

Запуск:  python -m unittest
"""

import hashlib
import hmac
import json
import logging
import os
import threading
import time
import unittest
from unittest import mock

TEACHER = "996555000000"
AIBEK = "996555111111"
NURAI = "996700222222"
APP_SECRET = "test-app-secret"
SEND_KEY = "strong-test-verify-token"

os.environ.update({
    "WHATSAPP_TOKEN": "test-token",
    "PHONE_NUMBER_ID": "123",
    "TEACHER_PHONE": TEACHER,
    "VERIFY_TOKEN": SEND_KEY,
    "APP_SECRET": APP_SECRET,
    "STUDENTS": f"Айбек:{AIBEK}; Нурай:{NURAI}",
    "SEND_DAYS": "off",
    "REPLY_MODE": "rules",
    "GEMINI_API_KEY": "",
    "ANTHROPIC_API_KEY": "",
})
logging.disable(logging.CRITICAL)

import bot  # noqa: E402  (импорт после настройки переменных окружения)
import learned  # noqa: E402

VALID = object()   # «подписать запрос правильным секретом»


def webhook_body(sender: str, text: str, msg_id: str) -> dict:
    """Такой JSON присылает Meta, когда человек пишет боту."""
    return {
        "object": "whatsapp_business_account",
        "entry": [{
            "id": "100",
            "changes": [{
                "field": "messages",
                "value": {
                    "messaging_product": "whatsapp",
                    "metadata": {"display_phone_number": "996700000000", "phone_number_id": "123"},
                    "contacts": [{"profile": {"name": "Test"}, "wa_id": sender}],
                    "messages": [{
                        "from": sender, "id": msg_id, "timestamp": "1764590000",
                        "type": "text", "text": {"body": text},
                    }],
                },
            }],
        }],
    }


def sign(raw: bytes, secret: str) -> str:
    return "sha256=" + hmac.new(secret.encode(), raw, hashlib.sha256).hexdigest()


class BotTestCase(unittest.TestCase):
    def setUp(self):
        self.client = bot.app.test_client()
        self.sent = []          # всё, что бот отправил бы в WhatsApp
        self.post_delay = 0     # сколько «идёт» один запрос к Meta
        patcher = mock.patch.object(bot, "_post", side_effect=self._fake_post)
        patcher.start()
        self.addCleanup(patcher.stop)
        self._threads_before = set(threading.enumerate())

    def _fake_post(self, payload: dict) -> dict:
        if self.post_delay:
            time.sleep(self.post_delay)
        self.sent.append(payload)
        return {"messaging_product": "whatsapp", "messages": [{"id": "wamid.out"}]}

    def wait_background(self):
        """Дождаться фоновых потоков, которые бот запустил во время теста."""
        for t in set(threading.enumerate()) - self._threads_before:
            t.join(timeout=10)

    def post_webhook(self, body: dict, signature=VALID):
        raw = json.dumps(body).encode()
        headers = {"Content-Type": "application/json"}
        if signature is VALID:
            signature = sign(raw, APP_SECRET)
        if signature is not None:
            headers["X-Hub-Signature-256"] = signature
        resp = self.client.post("/webhook", data=raw, headers=headers)
        self.wait_background()
        return resp

    def checkins_sent_to(self) -> list:
        """Кому из учеников ушёл шаблон рассылки."""
        return sorted(p["to"] for p in self.sent if p.get("type") == "template" and p["to"] != TEACHER)


class WebhookSignatureTest(BotTestCase):
    def test_rejects_requests_not_signed_by_meta(self):
        for name, msg_id, make_sig in [
            ("без подписи", "wamid.no-sig", lambda raw: None),
            ("подпись чужим секретом", "wamid.bad-sig", lambda raw: sign(raw, "attacker-secret")),
        ]:
            with self.subTest(name):
                body = webhook_body(TEACHER, "/рассылка", msg_id)
                resp = self.post_webhook(body, signature=make_sig(json.dumps(body).encode()))
                self.assertEqual(resp.status_code, 403)
        self.assertEqual(self.sent, [])

    def test_without_app_secret_bot_keeps_working(self):
        # Пока APP_SECRET не добавлен на хостинге, бот не должен перестать отвечать ученикам
        with mock.patch.object(bot, "APP_SECRET", ""):
            resp = self.post_webhook(webhook_body(AIBEK, "flex кантип?", "wamid.no-secret"), signature=None)
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len([p for p in self.sent if p["to"] == AIBEK]), 1)

    def test_signed_student_message_gets_answer(self):
        resp = self.post_webhook(webhook_body(AIBEK, "flex кантип?", "wamid.signed"))
        self.assertEqual(resp.status_code, 200)
        to_student = [p for p in self.sent if p["to"] == AIBEK and p["type"] == "text"]
        self.assertEqual(len(to_student), 1)
        self.assertIn("Flexbox", to_student[0]["text"]["body"])


class BroadcastTest(BotTestCase):
    def test_teacher_command_repeated_by_whatsapp_is_sent_once(self):
        body = webhook_body(TEACHER, "/рассылка", "wamid.teacher-cmd")
        self.post_webhook(body)
        self.post_webhook(body)   # WhatsApp прислал то же сообщение ещё раз
        self.assertEqual(self.checkins_sent_to(), [AIBEK, NURAI])

    def test_send_endpoint_refuses_default_key(self):
        with mock.patch.object(bot, "VERIFY_TOKEN", "moi-sekret-123"):
            resp = self.client.get("/send?key=moi-sekret-123")
        self.wait_background()
        self.assertEqual(resp.status_code, 403)
        self.assertEqual(self.checkins_sent_to(), [])

    def test_send_endpoint_refuses_wrong_key(self):
        resp = self.client.get("/send?key=wrong")
        self.wait_background()
        self.assertEqual(resp.status_code, 403)
        self.assertEqual(self.checkins_sent_to(), [])

    def test_send_endpoint_sends_to_every_student(self):
        resp = self.client.get(f"/send?key={SEND_KEY}")
        self.wait_background()
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(self.checkins_sent_to(), [AIBEK, NURAI])

    def test_second_broadcast_while_first_is_running_is_skipped(self):
        self.post_delay = 0.3
        self.client.get(f"/send?key={SEND_KEY}")
        self.client.get(f"/send?key={SEND_KEY}")
        self.wait_background()
        self.assertEqual(self.checkins_sent_to(), [AIBEK, NURAI])


class AiRepliesTest(BotTestCase):
    """Режим ИИ. Вместо Gemini — заготовленный ответ, всё остальное настоящее."""

    def setUp(self):
        super().setUp()
        self.ai_answer = "display: flex колдонуңуз 🙂"
        self.ai_calls = 0
        patches = [
            mock.patch.object(bot, "REPLY_MODE", "ai"),
            mock.patch.object(bot, "AI_ENABLED", True),
            mock.patch.object(bot, "GEMINI_API_KEY", "test-key"),
            mock.patch.object(bot, "_gemini", side_effect=self._fake_ai),
            mock.patch.dict(bot._daily, clear=True),
            mock.patch.dict(bot._history, clear=True),
        ]
        for p in patches:
            p.start()
            self.addCleanup(p.stop)

    def _fake_ai(self, messages: list) -> str:
        self.ai_calls += 1
        return self.ai_answer

    def student_says(self, text: str, n: int):
        self.post_webhook(webhook_body(AIBEK, text, f"wamid.{self.id()}.{n}"))

    def replies_to_student(self) -> list:
        return [p["text"]["body"] for p in self.sent if p["to"] == AIBEK and p["type"] == "text"]

    def reports_to_teacher(self) -> list:
        return [p["text"]["body"] for p in self.sent if p["to"] == TEACHER and p["type"] == "text"]

    # ---------- ❗ «Нужен ваш ответ» ----------
    def test_payment_question_is_flagged_for_teacher(self):
        self.ai_answer = "Жакшы суроо! Азыр айтып берем."
        self.student_says("Оплата качан болот?", 1)
        self.assertIn("❗", self.reports_to_teacher()[0])

    def test_ai_passing_question_to_teacher_is_flagged(self):
        self.ai_answer = "Бул суроону мугалимге жөнөтөм, ал өзү жооп берет."
        self.student_says("Менде бир жеке суроо бар", 1)
        self.assertIn("❗", self.reports_to_teacher()[0])

    def test_ordinary_ai_answer_is_not_flagged(self):
        self.student_says("flex кантип иштейт?", 1)
        report = self.reports_to_teacher()[0]
        self.assertIn(self.ai_answer, report)
        self.assertNotIn("❗", report)

    # ---------- Дневной лимит ИИ ----------
    def test_after_ai_limit_student_still_gets_rules_answer(self):
        with mock.patch.object(bot, "AI_DAILY_LIMIT", 1):
            self.student_says("flex кантип?", 1)
            self.student_says("flex кантип?", 2)
        self.assertEqual(self.ai_calls, 1)
        replies = self.replies_to_student()
        self.assertEqual(len(replies), 2)
        self.assertTrue(replies[1].startswith("*Flexbox*"), replies[1])

    def test_rude_message_does_not_use_ai_limit(self):
        with mock.patch.object(bot, "AI_DAILY_LIMIT", 1):
            self.student_says("ты дебил", 1)
            self.student_says("flex кантип?", 2)
        self.assertEqual(self.ai_calls, 1)

    def test_rules_mode_has_no_daily_limit(self):
        with mock.patch.object(bot, "REPLY_MODE", "rules"), mock.patch.object(bot, "AI_DAILY_LIMIT", 1):
            self.student_says("flex кантип?", 1)
            self.student_says("grid кантип?", 2)
        self.assertEqual(len(self.replies_to_student()), 2)


class ManyStudentsTest(BotTestCase):
    """Режим для большой группы: бот отвечает всем, копии учителю — только по делу."""

    STRANGER = "996777123456"

    def _stranger_body(self, text: str, msg_id: str) -> dict:
        body = webhook_body(self.STRANGER, text, msg_id)
        body["entry"][0]["changes"][0]["value"]["contacts"][0]["profile"]["name"] = "Эрлан"
        return body

    def test_answers_student_not_in_list_by_profile_name(self):
        with mock.patch.object(bot, "ANSWER_ALL", True):
            self.post_webhook(self._stranger_body("flex кантип?", "wamid.stranger-1"))
        to_student = [p for p in self.sent if p["to"] == self.STRANGER]
        self.assertEqual(len(to_student), 1)
        self.assertIn("Flexbox", to_student[0]["text"]["body"])
        to_teacher = [p["text"]["body"] for p in self.sent if p["to"] == TEACHER]
        self.assertIn("Эрлан", to_teacher[0])

    def test_answer_all_off_only_forwards_strangers(self):
        with mock.patch.object(bot, "ANSWER_ALL", False):
            self.post_webhook(self._stranger_body("flex кантип?", "wamid.stranger-2"))
        self.assertEqual([p for p in self.sent if p["to"] == self.STRANGER], [])
        self.assertEqual(len([p for p in self.sent if p["to"] == TEACHER]), 1)

    def test_copy_mode_needed_skips_answered_questions(self):
        with mock.patch.object(bot, "COPY_MODE", "needed"):
            self.post_webhook(webhook_body(AIBEK, "flex кантип?", "wamid.copy-1"))
            self.post_webhook(webhook_body(AIBEK, "Оплата качан?", "wamid.copy-2"))
            self.post_webhook(webhook_body(AIBEK, "ты дебил", "wamid.copy-3"))
        to_teacher = [p["text"]["body"] for p in self.sent if p["to"] == TEACHER]
        self.assertEqual(len(to_teacher), 2, to_teacher)          # оплата и грубость — да, flex — нет
        self.assertTrue(any("❗" in t for t in to_teacher))
        self.assertTrue(any("⚠️" in t for t in to_teacher))
        self.assertEqual(len([p for p in self.sent if p["to"] == AIBEK]), 3)


class PhotoTest(BotTestCase):
    """Фото с кодом: Gemini и скачивание из WhatsApp подменены, остальное настоящее."""

    def setUp(self):
        super().setUp()
        self.gemini_ok = True
        patches = [
            mock.patch.object(bot, "GEMINI_API_KEY", "test-key"),
            mock.patch.object(bot, "IMAGE_AI", True),
            mock.patch.object(bot, "download_media", return_value=(b"\x89PNG", "image/png")),
            mock.patch.object(bot, "ask_ai_image", side_effect=self._fake_vision),
            mock.patch.object(bot, "send_image", side_effect=self._fake_send_image),
            mock.patch.dict(bot._daily, clear=True),
        ]
        for p in patches:
            p.start()
            self.addCleanup(p.stop)
        self.images_to_teacher = 0

    def _fake_vision(self, name, image, mime, caption):
        if not self.gemini_ok:
            raise RuntimeError({"error": {"code": 503}})
        return "3-сапта `;` жок."

    def _fake_send_image(self, to, image, mime, caption=""):
        self.images_to_teacher += 1

    def _photo_body(self, msg_id: str, caption: str = "бул эмне ката?") -> dict:
        body = webhook_body(AIBEK, "", msg_id)
        msg = body["entry"][0]["changes"][0]["value"]["messages"][0]
        msg.pop("text")
        msg["type"] = "image"
        msg["image"] = {"id": "media-1", "mime_type": "image/png", "caption": caption}
        return body

    def test_photo_with_code_gets_explanation(self):
        self.post_webhook(self._photo_body("wamid.photo-1"))
        replies = [p["text"]["body"] for p in self.sent if p["to"] == AIBEK]
        self.assertEqual(len(replies), 2)              # «смотрю…» и ответ
        self.assertIn("`;` жок", replies[1])
        self.assertEqual(self.images_to_teacher, 0)

    def test_when_gemini_fails_teacher_gets_the_photo(self):
        self.gemini_ok = False
        self.post_webhook(self._photo_body("wamid.photo-2"))
        to_teacher = [p["text"]["body"] for p in self.sent if p["to"] == TEACHER]
        self.assertTrue(any("❗" in t for t in to_teacher))
        self.assertEqual(self.images_to_teacher, 1)

    def test_without_gemini_key_photo_goes_to_teacher(self):
        with mock.patch.object(bot, "GEMINI_API_KEY", ""):
            self.post_webhook(self._photo_body("wamid.photo-3"))
        replies = [p["text"]["body"] for p in self.sent if p["to"] == AIBEK]
        self.assertIn("текст гана", replies[0])
        self.assertEqual(len([p for p in self.sent if p["to"] == TEACHER]), 1)


class GeminiRetryTest(unittest.TestCase):
    def test_busy_gemini_is_retried_then_lite_model(self):
        calls = []

        class Resp:
            def __init__(self, code, data):
                self.status_code, self._data = code, data

            def json(self):
                return self._data

        def fake_post(url, **kw):
            calls.append(url)
            if len(calls) < 3:
                return Resp(503, {"error": "busy"})
            return Resp(200, {"candidates": [{"content": {"parts": [{"text": "ok"}]}}]})

        with mock.patch.object(bot, "GEMINI_API_KEY", "k"), \
                mock.patch.object(bot, "AI_MODEL", "gemini-flash-latest"), \
                mock.patch.object(bot.requests, "post", side_effect=fake_post), \
                mock.patch.object(bot.time, "sleep"):
            self.assertEqual(bot._gemini_call([], "sys"), "ok")
        self.assertEqual(len(calls), 3)
        self.assertIn("gemini-flash-lite-latest", calls[2])



class PendingCopiesTest(BotTestCase):
    """Без карты Meta не даёт боту писать учителю первым: копии копятся и уходят, когда учитель напишет."""

    def setUp(self):
        super().setUp()
        self.teacher_window_open = False
        bot._pending_copies.clear()
        self.addCleanup(bot._pending_copies.clear)

    def _fake_post(self, payload: dict) -> dict:
        if payload.get("to") == TEACHER and not self.teacher_window_open:
            raise RuntimeError({"error": {"code": 131047, "message": "Re-engagement message"}})
        return super()._fake_post(payload)

    def test_copy_waits_until_teacher_writes(self):
        self.post_webhook(webhook_body(AIBEK, "абракадабра непонятно", "wamid.pend-1"))
        self.assertEqual([p for p in self.sent if p["to"] == TEACHER], [])   # не дошло
        self.assertEqual(len(bot._pending_copies), 1)
        self.assertEqual(len([p for p in self.sent if p["to"] == AIBEK]), 1)   # ученик ответ получил

        self.teacher_window_open = True              # учитель написал «салам»
        self.post_webhook(webhook_body(TEACHER, "салам", "wamid.pend-2"))
        to_teacher = [p["text"]["body"] for p in self.sent if p["to"] == TEACHER]
        self.assertTrue(to_teacher[0].startswith("📬"), to_teacher)
        self.assertIn("абракадабра", to_teacher[1])
        self.assertEqual(len(bot._pending_copies), 0)

if __name__ == "__main__":
    unittest.main()


class BlockedPhoneTest(BotTestCase):
    """Номер из чёрного списка: один ответ в день, учителю ничего не приходит."""

    BLOCKED = "996505577656"

    def test_blocked_number_gets_one_reply_per_day_and_teacher_gets_nothing(self):
        with mock.patch.dict(bot._blocked_replied, clear=True):
            for n, text in enumerate(["Что такое smtp", "Бакыт гей ?", "Как утопить воду"]):
                self.post_webhook(webhook_body(self.BLOCKED, text, f"wamid.blocked-{n}"))
        to_blocked = [p for p in self.sent if p["to"] == self.BLOCKED]
        self.assertEqual(len(to_blocked), 1)
        self.assertEqual(to_blocked[0]["text"]["body"], bot.BLOCKED_REPLY)
        self.assertEqual([p for p in self.sent if p["to"] == TEACHER], [])


class TeacherBase(BotTestCase):
    """Общая подготовка для тестов команд учителя."""

    def setUp(self):
        super().setUp()
        self._n = 0
        import tempfile
        tmp = tempfile.NamedTemporaryFile(suffix=".txt", delete=False)
        tmp.close()
        for p in [mock.patch.object(bot, "BLOCKED_FILE", tmp.name),
                  mock.patch.object(bot, "BLOCKED_PHONES", set()),
                  mock.patch.dict(bot._blocked_replied, clear=True),
                  mock.patch.dict(bot._forwarded, clear=True),
                  mock.patch.dict(bot._last_from, clear=True),
                  mock.patch.object(bot, "COPY_MODE", "needed")]:
            p.start()
            self.addCleanup(p.stop)
        self.addCleanup(os.remove, tmp.name)

    def _fake_post(self, payload: dict) -> dict:
        self._n += 1
        self.sent.append(payload)
        return {"messaging_product": "whatsapp", "messages": [{"id": f"wamid.out-{self._n}"}]}

    def teacher_says(self, text: str, msg_id: str, reply_to: str = None):
        body = webhook_body(TEACHER, text, msg_id)
        if reply_to:
            body["entry"][0]["changes"][0]["value"]["messages"][0]["context"] = {"id": reply_to}
        self.post_webhook(body)

    def to(self, phone: str) -> list:
        return [p["text"]["body"] for p in self.sent if p["to"] == phone and p["type"] == "text"]

class TeacherCommandsTest(TeacherBase):
    """Учитель отвечает ученику через бота и блокирует номера командами."""

    def test_swipe_reply_goes_to_student(self):
        self.post_webhook(webhook_body(AIBEK, "Оплата качан?", "wamid.q1"))   # ❗ → учителю
        forwarded_id = next(f"wamid.out-{i + 1}" for i, p in enumerate(self.sent) if p["to"] == TEACHER)
        self.teacher_says("Оплата 5-числосуна чейин", "wamid.t1", reply_to=forwarded_id)
        self.assertIn("Оплата 5-числосуна чейин", self.to(AIBEK)[-1])
        self.assertIn("✅", self.to(TEACHER)[-1])

    def test_reply_command_by_phone(self):
        self.post_webhook(webhook_body(AIBEK, "flex кантип?", "wamid.q2"))
        self.teacher_says(f"/ответ +{AIBEK} Жакшы суроо!", "wamid.t2")
        self.assertIn("Жакшы суроо!", self.to(AIBEK)[-1])

    def test_reply_after_24_hours_is_not_sent(self):
        self.post_webhook(webhook_body(AIBEK, "flex кантип?", "wamid.q3"))
        bot._last_from[AIBEK] -= 25 * 3600
        before = len(self.to(AIBEK))
        self.teacher_says(f"/ответ {AIBEK} салам", "wamid.t3")
        self.assertEqual(len(self.to(AIBEK)), before)
        self.assertIn("24", self.to(TEACHER)[-1])

    def test_block_and_unblock_commands(self):
        self.teacher_says(f"/блок {NURAI}", "wamid.t4")
        self.assertIn(NURAI, bot.BLOCKED_PHONES)
        self.post_webhook(webhook_body(NURAI, "Оплата качан?", "wamid.q4"))
        self.assertFalse(any("Оплата" in t for t in self.to(TEACHER)))
        with open(bot.BLOCKED_FILE, encoding="utf-8") as f:
            self.assertIn(NURAI, f.read())
        self.teacher_says(f"/разблок {NURAI}", "wamid.t5")
        self.assertNotIn(NURAI, bot.BLOCKED_PHONES)
        self.post_webhook(webhook_body(NURAI, "Оплата качан?", "wamid.q5"))
        self.assertTrue(any("Оплата" in t for t in self.to(TEACHER)))

    def test_unknown_command_shows_help(self):
        self.teacher_says("/что-то", "wamid.t6")
        self.assertIn("/ответ", self.to(TEACHER)[-1])


class LearningTest(TeacherBase):
    """Учитель ответил через бота → «+» → бот сам отвечает на похожий вопрос."""

    def setUp(self):
        super().setUp()
        learned.reset_for_tests([])
        import tempfile
        tmp = tempfile.NamedTemporaryFile(suffix=".json", delete=False)
        tmp.close()
        os.remove(tmp.name)
        p = mock.patch.object(learned, "LEARNED_FILE", tmp.name)
        p.start()
        self.addCleanup(p.stop)
        self.addCleanup(lambda: os.path.exists(tmp.name) and os.remove(tmp.name))
        for d in (bot._forwarded_q, bot._last_question, bot._to_learn):
            pd = mock.patch.dict(d, clear=True)
            pd.start()
            self.addCleanup(pd.stop)

    def last_id_to(self, phone: str) -> str:
        return next(f"wamid.out-{i + 1}" for i in range(len(self.sent) - 1, -1, -1) if self.sent[i]["to"] == phone)

    def test_teacher_answer_is_learned_and_reused(self):
        self.post_webhook(webhook_body(AIBEK, "Экзамен качан болот?", "wamid.l1"))
        self.teacher_says("Экзамен 20-декабрда", "wamid.l2", reply_to=self.last_id_to(TEACHER))
        self.assertIn("Экзамен 20-декабрда", self.to(AIBEK)[-1])
        self.assertIn("Запомнить", self.to(TEACHER)[-1])
        self.teacher_says("+", "wamid.l3", reply_to=self.last_id_to(TEACHER))
        self.assertIn("Запомнил", self.to(TEACHER)[-1])

        teacher_msgs = len(self.to(TEACHER))
        self.post_webhook(webhook_body(NURAI, "экзамен качан болот", "wamid.l4"))
        self.assertEqual(self.to(NURAI)[-1], "Экзамен 20-декабрда")
        self.assertEqual(len(self.to(TEACHER)), teacher_msgs)    # учителя больше не дёргаем

    def test_without_plus_nothing_is_learned(self):
        self.post_webhook(webhook_body(AIBEK, "Экзамен качан болот?", "wamid.l5"))
        self.teacher_says("Экзамен 20-декабрда", "wamid.l6", reply_to=self.last_id_to(TEACHER))
        self.assertEqual(learned.all_items(), [])
        self.post_webhook(webhook_body(NURAI, "экзамен качан болот", "wamid.l7"))
        self.assertNotEqual(self.to(NURAI)[-1], "Экзамен 20-декабрда")

    def test_list_and_forget(self):
        learned.add("Экзамен качан?", "20-декабрда")
        self.teacher_says("/выучено", "wamid.l8")
        self.assertIn("1. «Экзамен качан?»", self.to(TEACHER)[-1])
        self.teacher_says("/забыть 1", "wamid.l9")
        self.assertEqual(learned.all_items(), [])


class SimilarityTest(unittest.TestCase):
    def test_similar_and_different_questions(self):
        self.assertGreaterEqual(learned.similarity("Экзамен качан болот?", "экзамен качан болот"), 0.7)
        self.assertGreaterEqual(learned.similarity("Сабак эртең барбы?", "эртең сабак барбы"), 0.7)
        self.assertLess(learned.similarity("Что такое smtp", "Что такое ftp"), 0.7)
        self.assertLess(learned.similarity("Сабак эртең барбы?", "эртең экзамен барбы"), 0.7)
