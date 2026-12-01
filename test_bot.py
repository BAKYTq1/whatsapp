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


if __name__ == "__main__":
    unittest.main()
