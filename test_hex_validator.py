"""
test_hex_validator.py

Unit-tests для hex_validator.py
Проверяют все аспекты валидации HEX-цветов.
"""

import unittest
from hex_validator import (
    is_valid_hex_color,
    validate_hex_color_detailed,
    extract_hex_colors,
    get_hex_colors_from_file,
    get_hex_colors_from_url,
    HexErrorType,
    HEX_COLOR_PATTERN,
    HEX_SHORT_PATTERN,
    HEX_LONG_PATTERN,
    HEX_STRICT_PATTERN
)
from unittest.mock import patch, MagicMock


class TestHexColorValidation(unittest.TestCase):
    """Тесты основной функции is_valid_hex_color."""

    def test_valid_colors_3_digit(self):
        """Тест: валидные 3-значные цвета."""
        valid_colors = ["#fff", "#000", "#abc", "#123", "#f0f", "#FfF", "#ABC"]
        for color in valid_colors:
            with self.subTest(color=color):
                self.assertTrue(is_valid_hex_color(color))

    def test_valid_colors_6_digit(self):
        """Тест: валидные 6-значные цвета."""
        valid_colors = ["#ffffff", "#000000", "#abcdef", "#123456", "#1a2b3c"]
        for color in valid_colors:
            with self.subTest(color=color):
                self.assertTrue(is_valid_hex_color(color))

    def test_invalid_missing_hash(self):
        """ОШИБКА 1: Отсутствует '#'."""
        invalid_colors = ["fff", "ffffff", "abc", "123456"]
        for color in invalid_colors:
            with self.subTest(color=color):
                self.assertFalse(is_valid_hex_color(color))

    def test_invalid_wrong_length(self):
        """ОШИБКА 2: Неверная длина."""
        invalid_colors = ["#ff", "#ffff", "#fffff", "#fffffff", "#f", "#"]
        for color in invalid_colors:
            with self.subTest(color=color):
                self.assertFalse(is_valid_hex_color(color))

    def test_invalid_characters(self):
        """ОШИБКА 3: Недопустимые символы."""
        invalid_colors = ["#ggg", "#ffg", "#xyz", "#fff!", "#-ff", "# fff"]
        for color in invalid_colors:
            with self.subTest(color=color):
                self.assertFalse(is_valid_hex_color(color))

    def test_invalid_type(self):
        """ОШИБКА 4: Неверный тип данных."""
        invalid_types = [None, 123, 12.34, [], {}]
        for value in invalid_types:
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    is_valid_hex_color(value)

    def test_invalid_empty_string(self):
        """ОШИБКА 5: Пустая строка."""
        with self.assertRaises(ValueError):
            is_valid_hex_color("")


class TestDetailedValidation(unittest.TestCase):
    """Тесты функции validate_hex_color_detailed."""

    def test_valid_rgb(self):
        """Валидный RGB цвет."""
        result = validate_hex_color_detailed("#abc")
        self.assertTrue(result['valid'])
        self.assertIsNone(result['error'])
        self.assertEqual(result['format'], 'RGB')

    def test_valid_rrggbb(self):
        """Валидный RRGGBB цвет."""
        result = validate_hex_color_detailed("#abcdef")
        self.assertTrue(result['valid'])
        self.assertIsNone(result['error'])
        self.assertEqual(result['format'], 'RRGGBB')

    def test_error_no_hash(self):
        """Ошибка: нет '#'."""
        result = validate_hex_color_detailed("fff")
        self.assertFalse(result['valid'])
        self.assertEqual(result['error'], HexErrorType.MISSING_HASH.value)

    def test_error_invalid_length(self):
        """Ошибка: неверная длина."""
        result = validate_hex_color_detailed("#ff")
        self.assertFalse(result['valid'])
        self.assertEqual(result['error'], HexErrorType.INVALID_LENGTH.value)

    def test_error_invalid_characters(self):
        """Ошибка: неверные символы."""
        result = validate_hex_color_detailed("#ggg")
        self.assertFalse(result['valid'])
        self.assertEqual(result['error'], HexErrorType.INVALID_CHARACTERS.value)


class TestExtractHexColors(unittest.TestCase):
    """Тесты функции extract_hex_colors."""

    def test_extract_basic(self):
        """Базовое извлечение из текста."""
        text = "color: #fff; bg: #1a2b3c;"
        result = extract_hex_colors(text)
        self.assertEqual(result, ["#fff", "#1a2b3c"])

    def test_extract_from_html(self):
        """Извлечение из HTML."""
        html = '<div style="color: #fff; background: #1a2b3c;"><p>Text in #ABC</p></div>'
        result = extract_hex_colors(html)
        self.assertEqual(result, ["#fff", "#1a2b3c", "#ABC"])

    def test_extract_empty(self):
        """Извлечение из пустого текста."""
        self.assertEqual(extract_hex_colors(""), [])
        self.assertEqual(extract_hex_colors("no colors here"), [])

    def test_extract_short_only(self):
        """Извлечение только 3-значных."""
        text = "#fff #1a2b3c #abc"
        result = extract_hex_colors(text, pattern_type='short')
        self.assertEqual(result, ["#fff", "#abc"])

    def test_extract_long_only(self):
        """Извлечение только 6-значных."""
        text = "#fff #1a2b3c #abc #abcdef"
        result = extract_hex_colors(text, pattern_type='long')
        self.assertEqual(result, ["#1a2b3c", "#abcdef"])


class TestFileAndURL(unittest.TestCase):
    """Тесты для файлов и URL."""

    def test_extract_from_file(self):
        """Извлечение из файла."""
        colors = get_hex_colors_from_file("test_file.txt")
        self.assertGreater(len(colors), 0)
        self.assertIn("#fff", colors)
        self.assertIn("#000", colors)

    def test_file_not_found(self):
        """Файл не найден."""
        with self.assertRaises(FileNotFoundError):
            get_hex_colors_from_file("nonexistent.txt")

    @patch('requests.get')
    def test_extract_from_url(self, mock_get):
        """Извлечение из URL."""
        mock_get.return_value.text = '<div style="color: #fff; background: #1a2b3c;">'
        mock_get.return_value.raise_for_status = lambda: None

        colors = get_hex_colors_from_url("http://example.com")
        self.assertEqual(colors, ["#fff", "#1a2b3c"])


class TestRegexPatterns(unittest.TestCase):
    """Тесты regex паттернов."""

    def test_hex_color_pattern(self):
        """Основной паттерн."""
        self.assertIsNotNone(HEX_COLOR_PATTERN.search("#fff"))
        self.assertIsNotNone(HEX_COLOR_PATTERN.search("#1a2b3c"))

    def test_hex_short_pattern(self):
        """Только 3-значные."""
        self.assertIsNotNone(HEX_SHORT_PATTERN.search("#fff"))
        self.assertIsNone(HEX_SHORT_PATTERN.search("#ffffff"))

    def test_hex_long_pattern(self):
        """Только 6-значные."""
        self.assertIsNotNone(HEX_LONG_PATTERN.search("#ffffff"))
        self.assertIsNone(HEX_LONG_PATTERN.search("#fff"))

    def test_hex_strict_pattern(self):
        """Строгая валидация."""
        self.assertIsNotNone(HEX_STRICT_PATTERN.match("#fff"))
        self.assertIsNone(HEX_STRICT_PATTERN.match(" #fff"))
        self.assertIsNone(HEX_STRICT_PATTERN.match("#fff "))


class TestBoundaryAndEdgeCases(unittest.TestCase):
    """Граничные и особые случаи."""

    def test_all_black(self):
        """Все нули (чёрный)."""
        self.assertTrue(is_valid_hex_color("#000"))
        self.assertTrue(is_valid_hex_color("#000000"))

    def test_all_white(self):
        """Все F (белый)."""
        self.assertTrue(is_valid_hex_color("#fff"))
        self.assertTrue(is_valid_hex_color("#ffffff"))

    def test_mixed_case(self):
        """Смешанный регистр."""
        self.assertTrue(is_valid_hex_color("#FfF"))
        self.assertTrue(is_valid_hex_color("#1A2b3C"))

    def test_performance_large_text(self):
        """Производительность на большом тексте."""
        text = " ".join(["#fff"] * 1000)
        result = extract_hex_colors(text)
        self.assertEqual(len(result), 1000)


class TestUserInput(unittest.TestCase):
    """Тесты интерактивного пользовательского ввода."""

    @patch('builtins.input', side_effect=['#fff', 'quit'])
    def test_user_input_valid_color(self, mock_input):
        """Тест ввода валидного цвета."""
        result = validate_hex_color_detailed('#fff')
        self.assertTrue(result['valid'])
        self.assertEqual(result['format'], 'RGB')

    @patch('builtins.input', side_effect=['ggg', 'quit'])
    def test_user_input_invalid_color(self, mock_input):
        """Тест ввода невалидного цвета."""
        result = validate_hex_color_detailed('ggg')
        self.assertFalse(result['valid'])

    def test_user_input_empty(self):
        """Тест пустого ввода."""
        with self.assertRaises(ValueError):
            is_valid_hex_color("")


if __name__ == '__main__':
    unittest.main()
