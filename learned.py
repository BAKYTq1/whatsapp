"""Ответы, которым бота научил учитель.

Учитель отвечает ученику через бота, бот спрашивает «Запомнить?», учитель отвечает «+».
После этого на похожий вопрос бот отвечает сам, без учителя.

Где хранится:
- если заданы SUPABASE_URL и SUPABASE_KEY, то в таблице Supabase (не пропадает при перезапуске);
- иначе в файле learned.json. На бесплатном Render файл стирается при перезапуске и деплое.
"""
import difflib
import json
import logging
import os
import re
import threading
import time

import requests

log = logging.getLogger("bot")

LEARNED_FILE = os.environ.get("LEARNED_FILE", "learned.json")
SUPABASE_URL = os.environ.get("SUPABASE_URL", "").rstrip("/")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY", "")
SUPABASE_TABLE = os.environ.get("SUPABASE_TABLE", "learned_answers")
# Насколько вопрос должен быть похож на выученный (0..1). Выше — строже.
MATCH_THRESHOLD = float(os.environ.get("LEARNED_MATCH", "0.7"))

_lock = threading.Lock()
_items = []          # [{"id": ..., "question": ..., "answer": ..., "created": ...}]
_loaded = False

# Слова, которые есть почти в любом вопросе: по ним похожесть не считаем
_STOP = {"что", "как", "это", "такое", "где", "когда", "почему", "можно", "есть", "мне", "мой", "моя",
         "эмне", "кантип", "деген", "качан", "кайда", "барбы", "болот", "керек", "менин", "сураныч",
         "the", "what", "how", "is", "a", "an", "to", "и", "в", "на", "а", "же", "бы", "ли", "ли"}


def _norm(text: str) -> str:
    return " ".join(re.findall(r"\w+", text.lower().replace("ё", "е")))


def _words(text: str) -> set:
    return {w for w in _norm(text).split() if w not in _STOP and len(w) > 1}


def similarity(a: str, b: str) -> float:
    """Похожесть двух вопросов 0..1: по общим словам и по написанию."""
    na, nb = _norm(a), _norm(b)
    if not na or not nb:
        return 0.0
    if na == nb:
        return 1.0
    wa, wb = _words(a), _words(b)
    if not wa or not wb:
        return 0.0
    jaccard = len(wa & wb) / len(wa | wb)
    # Сравнение по написанию — только для длинных вопросов: в коротких «smtp»/«ftp» слишком похожи.
    ca, cb = " ".join(sorted(wa)), " ".join(sorted(wb))
    if min(len(ca), len(cb)) >= 20:
        return max(jaccard, difflib.SequenceMatcher(None, ca, cb).ratio())
    return jaccard


# ---------- Хранилище ----------
def _sb_headers() -> dict:
    return {"apikey": SUPABASE_KEY, "Authorization": f"Bearer {SUPABASE_KEY}",
            "Content-Type": "application/json", "Prefer": "return=representation"}


def _use_supabase() -> bool:
    return bool(SUPABASE_URL and SUPABASE_KEY)


def _load():
    global _loaded, _items
    if _loaded:
        return
    try:
        if _use_supabase():
            r = requests.get(f"{SUPABASE_URL}/rest/v1/{SUPABASE_TABLE}?select=*&order=id",
                             headers=_sb_headers(), timeout=15)
            r.raise_for_status()
            _items = r.json()
        else:
            with open(LEARNED_FILE, encoding="utf-8") as f:
                _items = json.load(f)
    except FileNotFoundError:
        _items = []
    except Exception as e:  # noqa: BLE001
        log.error("Не удалось загрузить выученные ответы: %s", e)
        _items = []
        return   # попробуем снова при следующем обращении
    _loaded = True


def _save_file():
    if _use_supabase():
        return
    try:
        with open(LEARNED_FILE, "w", encoding="utf-8") as f:
            json.dump(_items, f, ensure_ascii=False, indent=1)
    except OSError as e:
        log.error("Не удалось сохранить %s: %s", LEARNED_FILE, e)


def all_items() -> list:
    with _lock:
        _load()
        return list(_items)


def add(question: str, answer: str) -> dict:
    """Запомнить пару. Если такой вопрос уже был — обновить ответ."""
    with _lock:
        _load()
        for item in _items:
            if _norm(item["question"]) == _norm(question):
                item["answer"] = answer
                if _use_supabase():
                    requests.patch(f"{SUPABASE_URL}/rest/v1/{SUPABASE_TABLE}?id=eq.{item['id']}",
                                   headers=_sb_headers(), json={"answer": answer}, timeout=15).raise_for_status()
                _save_file()
                return item
        item = {"question": question.strip(), "answer": answer.strip(), "created": int(time.time())}
        if _use_supabase():
            r = requests.post(f"{SUPABASE_URL}/rest/v1/{SUPABASE_TABLE}",
                              headers=_sb_headers(), json=item, timeout=15)
            r.raise_for_status()
            item = r.json()[0]
        else:
            item["id"] = max((i["id"] for i in _items), default=0) + 1
        _items.append(item)
        _save_file()
        return item


def remove(number: int):
    """Удалить по номеру из списка /выучено (1, 2, 3…). Возвращает удалённое или None."""
    with _lock:
        _load()
        if not 1 <= number <= len(_items):
            return None
        item = _items.pop(number - 1)
        if _use_supabase():
            requests.delete(f"{SUPABASE_URL}/rest/v1/{SUPABASE_TABLE}?id=eq.{item['id']}",
                            headers=_sb_headers(), timeout=15).raise_for_status()
        _save_file()
        return item


def find(question: str):
    """Ответ на самый похожий выученный вопрос или None."""
    best, best_score = None, 0.0
    for item in all_items():
        score = similarity(question, item["question"])
        if score > best_score:
            best, best_score = item, score
    if best and best_score >= MATCH_THRESHOLD:
        return best["answer"]
    return None


def reset_for_tests(items=None):
    global _items, _loaded
    with _lock:
        _items = list(items or [])
        _loaded = True
