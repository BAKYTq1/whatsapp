"""
Тесты ответов без ИИ (faq.py).

Запуск:  python -m unittest
Если бот ответил не то — добавьте фразу сюда, чтобы ошибка не вернулась.
"""

import unittest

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
