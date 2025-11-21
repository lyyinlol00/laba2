"""
hex_validator.py

Модуль для проверки и извлечения HEX-цветов.
Поддерживает форматы: #RGB, #RRGGBB (регистронезависимо).

ОПИСАНИЕ REGEX-ВЫРАЖЕНИЙ:
========================

1. HEX_COLOR_PATTERN (основное):
   r'#[0-9a-fA-F]{3}(?:[0-9a-fA-F]{3})?\b'
   
   Разбор:
   - # : Литеральный символ '#'
   - [0-9a-fA-F]{3} : Ровно 3 шестнадцатеричных символа (R, G, B)
   - (?:[0-9a-fA-F]{3})? : Опциональная группа (неиспользуемая) из 3 символов
   - \b : Граница слова (чтобы не ловить #123456789)
   
   Поддерживает: #RGB и #RRGGBB форматы
   Примеры: #fff, #1aF, #1a2b3c, #FfFfFf

2. HEX_SHORT_PATTERN (только 3-значные):
   r'#[0-9a-fA-F]{3}\b'
   
   Поддерживает только: #RGB
   Примеры: #abc, #123, #fff

3. HEX_LONG_PATTERN (только 6-значные):
   r'#[0-9a-fA-F]{6}\b'
   
   Поддерживает только: #RRGGBB
   Примеры: #1a2b3c, #ffffff, #ABC123

4. HEX_STRICT_PATTERN (строгий, без граничных проверок):
   r'^#[0-9a-fA-F]{3}(?:[0-9a-fA-F]{3})?$'
   
   ^ и $ - начало и конец строки
   Используется для полной валидации строки (без finditer)
"""

import re
from typing import List, Pattern
from enum import Enum

try:
    import requests
except ImportError:
    requests = None


class HexErrorType(Enum):
    """Типы ошибок при валидации HEX-цветов."""
    MISSING_HASH = "Отсутствует символ '#'"
    INVALID_LENGTH = "Неверная длина (ожидается 3 или 6 символов после '#')"
    INVALID_CHARACTERS = "Содержит недопустимые символы (не шестнадцатеричные)"
    NOT_STRING = "Значение не является строкой"
    EMPTY = "Пустая строка"
    EXTRA_CHARACTERS = "Лишние символы перед или после"


# Регулярные выражения
HEX_COLOR_PATTERN: Pattern[str] = re.compile(r'#[0-9a-fA-F]{3}(?:[0-9a-fA-F]{3})?\b')
HEX_SHORT_PATTERN: Pattern[str] = re.compile(r'#[0-9a-fA-F]{3}\b')
HEX_LONG_PATTERN: Pattern[str] = re.compile(r'#[0-9a-fA-F]{6}\b')
HEX_STRICT_PATTERN: Pattern[str] = re.compile(r'^#[0-9a-fA-F]{3}(?:[0-9a-fA-F]{3})?$')


def is_valid_hex_color(color: str) -> bool:
    """
    Проверяет, является ли строка валидным HEX-цветом (#RGB или #RRGGBB).

    Args:
        color (str): Строка для проверки.

    Returns:
        bool: True, если цвет валиден.

    Raises:
        TypeError: Если color не строка.

    Examples:
        >>> is_valid_hex_color("#fff")
        True
        >>> is_valid_hex_color("#1a2b3c")
        True
        >>> is_valid_hex_color("red")
        False
    """
    if not isinstance(color, str):
        raise TypeError(f"{HexErrorType.NOT_STRING.value}: получено {type(color).__name__}")
    
    if not color:
        raise ValueError(HexErrorType.EMPTY.value)
    
    return bool(HEX_STRICT_PATTERN.match(color))


def validate_hex_color_detailed(color: str) -> dict:
    """
    Детальная проверка HEX-цвета с указанием типа ошибки.

    Args:
        color (str): Строка для проверки.

    Returns:
        dict: {'valid': bool, 'error': str или None, 'format': str или None}
    """
    if not isinstance(color, str):
        return {'valid': False, 'error': HexErrorType.NOT_STRING.value, 'format': None}
    
    if not color:
        return {'valid': False, 'error': HexErrorType.EMPTY.value, 'format': None}
    
    if not color.startswith('#'):
        return {'valid': False, 'error': HexErrorType.MISSING_HASH.value, 'format': None}
    
    hex_part = color[1:]
    
    # Проверка на допустимые символы
    if not all(c in '0123456789abcdefABCDEF' for c in hex_part):
        return {'valid': False, 'error': HexErrorType.INVALID_CHARACTERS.value, 'format': None}
    
    # Проверка длины
    if len(hex_part) == 3:
        return {'valid': True, 'error': None, 'format': 'RGB'}
    elif len(hex_part) == 6:
        return {'valid': True, 'error': None, 'format': 'RRGGBB'}
    else:
        return {'valid': False, 'error': HexErrorType.INVALID_LENGTH.value, 'format': None}


def extract_hex_colors(text: str, pattern_type: str = 'all') -> List[str]:
    """
    Извлекает все валидные HEX-цвета из текста.

    Args:
        text (str): Входной текст.
        pattern_type (str): 'all' (3 или 6 символов), 'short' (только 3), 'long' (только 6).

    Returns:
        List[str]: Список найденных HEX-цветов в порядке появления.
    """
    if not isinstance(text, str):
        raise TypeError(f"{HexErrorType.NOT_STRING.value}: получено {type(text).__name__}")
    
    if pattern_type == 'all':
        pattern = HEX_COLOR_PATTERN
    elif pattern_type == 'short':
        pattern = HEX_SHORT_PATTERN
    elif pattern_type == 'long':
        pattern = HEX_LONG_PATTERN
    else:
        raise ValueError(f"pattern_type должен быть 'all', 'short' или 'long', получено '{pattern_type}'")
    
    return [match.group(0) for match in pattern.finditer(text)]


def get_hex_colors_from_file(file_path: str) -> List[str]:
    """
    Читает файл и извлекает HEX-цвета.

    Args:
        file_path (str): Путь к файлу.

    Returns:
        List[str]: Список найденных HEX-цветов.

    Raises:
        FileNotFoundError: Если файл не найден.
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            text = f.read()
        return extract_hex_colors(text)
    except FileNotFoundError:
        raise FileNotFoundError(f"Файл не найден: {file_path}")


def get_hex_colors_from_url(url: str) -> List[str]:
    """
    Загружает веб-страницу и извлекает HEX-цвета.

    Args:
        url (str): URL страницы.

    Returns:
        List[str]: Список найденных HEX-цветов.

    Raises:
        Exception: При ошибке загрузки или если requests не установлен.
    """
    if requests is None:
        raise ImportError("requests не установлен. Установите с помощью: pip install requests")
    
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return extract_hex_colors(response.text)
    except requests.RequestException as e:
        raise Exception(f"Ошибка загрузки URL: {e}")


def interactive_user_input():
    """
    Интерактивный режим валидации HEX-цветов.
    Позволяет пользователю вводить цвета с клавиатуры.
    
    Returns:
        None
    """
    print("\nHEX Color Validator - Interactive Mode")
    print("Enter HEX colors to validate (type 'quit' to exit)")
    print("Examples: #fff, #1a2b3c, #000000\n")
    
    while True:
        try:
            user_input = input("Enter HEX color: ").strip()
            
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("Goodbye!")
                break
            
            if not user_input:
                print("Please enter a color\n")
                continue
            
            result = validate_hex_color_detailed(user_input)
            if result['valid']:
                print(f"  VALID ({result['format']} format)\n")
            else:
                print(f"  INVALID: {result['error']}\n")
        except KeyboardInterrupt:
            print("\n\nExiting...")
            break
        except Exception as e:
            print(f"Error: {e}\n")
