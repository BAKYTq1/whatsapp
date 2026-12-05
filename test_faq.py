"""
Тесты ответов без ИИ (faq.py).

Запуск:  python -m unittest
Если бот ответил не то — добавьте фразу сюда, чтобы ошибка не вернулась.
"""

import unittest

import faq
from faq import find_answer, is_rude


class RudeFilterTest(unittest.TestCase):
    def test_normal_words_are_not_rude(self):
        for text in [
            "Что требуется в задании?",       # «ебу» внутри «требуется»
            "Где употребляется flex?",         # «бля» внутри «употребляется»
            "Я начал учебу, все нравится",     # «ебу» внутри «учебу»
            "Учёба жакшы",                     # «еба» внутри «учеба»
            "Энени көрдүм",                    # «энени» — обычное «маму»
            "У меня отвалился сервер",         # «отвали» внутри «отвалился»
            "Колебания в анимации",            # «ебан» внутри «колебания»
            "Извините за тупой вопрос",        # ученик ругает себя, а не бота
        ]:
            with self.subTest(text=text):
                self.assertFalse(is_rude(text))

    def test_swearing_is_rude(self):
        for text in [
            "ты дебил",
            "иди нахуй",
            "заебал уже",
            "Пошёл ты",
            "сука",
            "блять не работает",
            "ёбаный код",
            "дура, бот",
            "отвали",
            "акмак",
            "энеңди сигейин",
        ]:
            with self.subTest(text=text):
                self.assertTrue(is_rude(text))


class RulesTest(unittest.TestCase):
    def test_check_in_replies_are_not_sent_to_teacher(self):
        # «баары» (всё) — это не «баа» (цена/оценка)
        for text in ["Баары жакшы", "баары жакшы, рахмат"]:
            with self.subTest(text=text):
                answer, need_teacher = find_answer(text)
                self.assertFalse(need_teacher)
                self.assertTrue(answer.startswith("Азаматсыз!"), answer)

    def test_word_inside_another_word_does_not_pick_topic(self):
        for text, wrong_answer in [
            ("Хочу информацию о курсе", "Форма мисалы"),          # «форма» в «информацию»
            ("Адрес учебного центра?", "Элементти ортого"),       # «центр» в «центра»
            ("Как включить звук?", "React'те тизме"),             # «ключ» в «включить»
            ("Какая категория у задания?", "*HTML* — бул"),      # «тег» в «категория»
            ("Можно заниматься с телефона?", "Телефонго ылайыктоо"),  # не про адаптивную вёрстку
            ("Мугалим катары сизге рахмат", "Ката чыкса"),        # «катары» = «как», а не «ошибка»
        ]:
            with self.subTest(text=text):
                answer, _ = find_answer(text)
                self.assertFalse(answer.startswith(wrong_answer), answer)

    def test_topics_are_still_found(self):
        for text, expected_start, expected_teacher in [
            ("Салам, flex кантип?", "*Flexbox*", False),
            ("Как выровнять по центру?", "Элементти ортого", False),
            ("Тегдер деген эмне?", "*HTML* — бул", False),
            ("Как подключить CSS?", "CSS файлын HTML'ге", False),
            ("Сабактын баасы канча?", "Бул суроону мугалимге", True),
            ("Оплата до какого числа?", "Бул суроону мугалимге", True),
            ("Как сделать сайт под телефон?", "Телефонго ылайыктоо", False),
            ("Ката чыкты, эмне кылам?", "Ката чыкса", False),
            ("Кодумда катасы бар", "Ката чыкса", False),
        ]:
            with self.subTest(text=text):
                answer, need_teacher = find_answer(text)
                self.assertTrue(answer.startswith(expected_start), answer)
                self.assertEqual(need_teacher, expected_teacher)


# Начало ответа, по которому видно, какое правило сработало
OK = "👍"
POSITIVE = "Азаматсыз!"
HARD = "Кыйын болсо"
GREETING = "Салам! 👋"
THANKS = "Эч нерсе эмес!"
ASK = "Албетте, жазыңыз"
ADVICE = "Кеңеш:"
TEACHER = "Бул суроону мугалимге"


class StudentMessagesTest(unittest.TestCase):
    """Как ученики пишут на самом деле: коротко, с окончаниями, латиницей.
    Бот ответил не то — добавьте фразу сюда с правильным началом ответа."""

    def test_answers(self):
        for text, expected_start in [
            # короткие ответы на рассылку — не вопрос учителю
            ("Ок", OK),
            ("ok", OK),
            ("👍", OK),
            ("Макул", OK),
            ("Ооба", OK),
            ("Түшүндүм", OK),
            ("Все понятно", OK),
            ("Не понятно", HARD),
            ("Түшүнбөдүм", HARD),
            ("Түшүнүксүз болуп жатат", HARD),
            ("Бир аз кыйын", HARD),
            ("Ничего не понимаю", HARD),
            ("Жакшы", POSITIVE),
            ("jakshy", POSITIVE),
            ("salam", GREETING),
            ("rahmat", THANKS),
            ("Spasibo", THANKS),
            ("Благодарю", THANKS),
            ("Суроом бар", ASK),
            ("Есть вопрос", ASK),
            ("Лень заниматься", ADVICE),
            ("Убактым жок", ADVICE),
            ("Нет времени учиться", ADVICE),
            ("Эмнеден баштасам болот?", ADVICE),
            # приветствие или «ок» рядом с вопросом — отвечаем на вопрос
            ("Салам, суроом бар: flex кантип иштейт?", "*Flexbox*"),
            ("Ок, а как сделать grid?", "*Grid*"),
            # темы, в том числе с русскими окончаниями
            ("JavaScript деген эмне?", "*JavaScript*"),
            ("Что такое JS?", "*JavaScript*"),
            ("Как сделать кнопку?", "Форма мисалы"),
            ("Как сделать форму регистрации?", "Форма мисалы"),
            ("Как сделать кнопку круглой?", "Чек жана бурчтарды"),
            ("Выдаёт ошибку", "Ката чыкса"),
            ("Консолдо ката чыгып жатат", "Ката чыкса"),
            ("Как открыть консоль?", "Маанини текшерүү"),
            ("Консоль деген эмне?", "Маанини текшерүү"),
            ("script иштебей жатат", "Скрипт иштебесе"),
            ("Не могу вставить картинку", "Сүрөт кошуу"),
            ("Как добавить картинку на сайт?", "Сүрөт кошуу"),
            ("Как подключить шрифт?", "Шрифт:"),
            ("Стили не применяются", "CSS файлын HTML'ге"),
            ("CSS иштебей жатат", "CSS файлын HTML'ге"),
            ("Как работают условия?", "Шарт мисалы"),
            ("Сайт на телефоне криво", "Телефонго ылайыктоо"),
            ("Как задеплоить сайт?", "Сайтты акысыз"),
            ("Как создать репозиторий?", "Git негизги"),
            ("Как получить данные с сервера?", "Серверден маалымат"),
            ("Как поменять цвет текста?", "*CSS* — бул"),
            ("Как сделать таблицу?", "Таблица:"),
            ("Не могу решить задачу", "Үй тапшырма боюнча"),
            ("Кандай сайттан практика кылсам болот?", "Практика үчүн"),
            # организационное — к учителю
            ("Сабак качан болот?", TEACHER),
            ("Кечээ сабакка келген жокмун", TEACHER),
            ("Мен сабакты калтырдым", TEACHER),
            ("Видео сабак кайда?", TEACHER),
            ("Мугалим менен кантип байланышсам болот?", TEACHER),
            ("Сабактын убактысы качан?", TEACHER),
        ]:
            with self.subTest(text=text):
                answer, need_teacher = find_answer(text)
                self.assertTrue(answer.startswith(expected_start), answer)
                self.assertEqual(need_teacher, expected_start == TEACHER)


class TeacherQuestionTest(unittest.TestCase):
    """Вопросы, на которые отвечает только учитель (нужно и в режиме ИИ, чтобы поставить ❗)."""

    def test_detects_teacher_questions(self):
        from faq import is_teacher_question
        for text, expected in [
            ("Оплата качан болот?", True),
            ("Эртең ооруп калдым, келе албайм", True),
            ("Салам! Оплата и flex — как сделать?", True),   # оплата важнее, даже рядом с темой
            ("flex кантип иштейт?", False),
            ("Баары жакшы", False),
        ]:
            with self.subTest(text=text):
                self.assertEqual(is_teacher_question(text), expected)


if __name__ == "__main__":
    unittest.main()


class LogFromWhatsappTest(unittest.TestCase):
    """Сообщения из реального лога, на которых бот ошибался."""

    def test_insults_are_rude(self):
        for text in ["Бакыт гей ?", "ты лох", "suka", "pidor", "иди нахуй"]:
            self.assertTrue(faq.is_rude(text), text)

    def test_gaming_words_are_not_rude(self):
        for text in ["геймер", "гейминг сайт", "game over", "блох"]:
            self.assertFalse(faq.is_rude(text), text)

    def test_real_questions_get_real_answers(self):
        answer, need_teacher = faq.find_answer("Что такое smtp")
        self.assertIn("SMTP", answer)
        self.assertFalse(need_teacher)
        answer, need_teacher = faq.find_answer("Что такое front end ?")
        self.assertIn("Frontend", answer)
        self.assertFalse(need_teacher)

    def test_trolling_and_complaints_do_not_call_teacher(self):
        for text in ["Как удалить тебя из ватсап", "Как утопить воду", "Жаояп",
                     "Сен менин берген суроомо жооп бербей жатасын"]:
            self.assertFalse(faq.find_answer(text)[1], text)

    def test_complaint_with_real_question_answers_the_question(self):
        answer, _ = faq.find_answer("жооп бербей жатасын, flex кантип иштейт?")
        self.assertIn("Flexbox", answer)


class TypoTest(unittest.TestCase):
    """«smpt» → «Балким «smtp» дегениңиз?» и ответ про SMTP."""

    def test_typo_in_tech_word_is_guessed(self):
        for typed, meant, topic in [("Что такое smpt", "smtp", "SMTP"),
                                    ("fucntion кантип жазылат", "function", ""),
                                    ("javasript деген эмне", "javascript", ""),
                                    ("guthub", "github", "")]:
            answer, _ = faq.find_answer(typed)
            self.assertIn(f"«{meant}»", answer, typed)
            self.assertIn(topic, answer, typed)

    def test_correct_word_has_no_guess(self):
        answer, _ = faq.find_answer("Что такое smtp")
        self.assertNotIn("Балким", answer)

    def test_ordinary_words_are_not_typos(self):
        for text in ["когда", "тема", "баары", "import from react", "with", "fonts"]:
            self.assertNotIn("Балким", faq.find_answer(text)[0], text)

    def test_typos_in_other_topics(self):
        for typed, topic in [("bootstarp", "Bootstrap"), ("onclik", "onclick"), ("promse", "promise"),
                             ("margn", "margin"), ("gtihub", "github")]:
            answer, _ = faq.find_answer(typed)
            self.assertIn("Балким", answer, typed)
            self.assertIn(topic.lower(), answer.lower(), typed)

    def test_redux_topic(self):
        for text in ["redux toolkit", "что такое редакс", "useSelector кантип"]:
            self.assertIn("Redux", faq.find_answer(text)[0], text)

    def test_language_and_login_questions(self):
        for text in ["Русский язык есть", "Орус тили барбы?", "Кантип кирсем болот", "как войти"]:
            answer, need_teacher = faq.find_answer(text)
            self.assertFalse(need_teacher, text)
            self.assertNotEqual(answer, faq.DEFAULT_ANSWER, text)
        self.assertIn("Flexbox", faq.find_answer("flex на русском объясни")[0])

    def test_forwarded_bot_announcement_is_not_a_payment_question(self):
        text = ("Салам, окуучулар! Эми бизде окуу боюнча жардамчы бот бар 🤖 Номер: +996 227 190 230. "
                "Төлөм, жадыбал, сабак калтыруу боюнча суроолор мага жөнөтүлөт")
        answer, need_teacher = faq.find_answer(text)
        self.assertFalse(need_teacher)
        self.assertIn("бул мен", answer)
