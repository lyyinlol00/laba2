"""
main.py

Основная программа с интерактивным вводом HEX-цветов.
Пользователь может вводить цвета и получать результаты валидации.
"""

from hex_validator import (
    is_valid_hex_color,
    validate_hex_color_detailed,
    extract_hex_colors,
    get_hex_colors_from_file,
    get_hex_colors_from_url
)
from urllib.parse import urlparse


def show_menu():
    """Показать меню выбора режима."""
    print("\n" + "=" * 60)
    print("ПРОВЕРКА HEX-ЦВЕТОВ — ГЛАВНОЕ МЕНЮ")
    print("=" * 60)
    print("\n1. Проверить один цвет")
    print("2. Найти и проверить цвета в тексте")
    print("3. Проверить цвета по URL")
    print("4. Проверить цвета из файла")
    print("5. Показать примеры")
    print("6. Выход")
    print()


def mode_single_validation():
    """Режим 1: Валидация одного цвета."""
    print("\n--- Валидация одного цвета ---")
    print("Введите HEX-цвет (например, #fff, #1a2b3c или введите 'назад' чтобы вернуться):\n")
    
    while True:
        color = input("Введите HEX-цвет: ").strip()
        
        if color.lower() == 'назад':
            break
        
        if not color:
            print("Пожалуйста, введите цвет\n")
            continue
        
        result = validate_hex_color_detailed(color)
        
        if result['valid']:
            print(f"\n  Статус: ВАЛИДНЫЙ")
            print(f"  Формат: {result['format']}")
            print(f"  Цвет: {color}\n")
        else:
            print(f"\n  Статус: НЕВАЛИДНЫЙ")
            print(f"  Ошибка: {result['error']}")
            print(f"  Цвет: {color}\n")


def mode_multiple_validation():
    """Режим 2: Валидация нескольких цветов из текста."""
    print("\n--- Поиск цветов в тексте ---")
    print("Введите текст с HEX-цветами (например, 'Используйте #fff для белого и #000 для чёрного')")
    print("Введите 'назад' чтобы вернуться\n")
    
    text = input("Введите текст: ").strip()
    
    if text.lower() == 'назад':
        return
    
    if not text:
        print("Текст не введён")
        return
    
    colors = extract_hex_colors(text)
    
    if colors:
        print(f"\nНайдено {len(colors)} HEX-цветов:")
        for i, color in enumerate(colors, 1):
            print(f"  {i}. {color}")
    else:
        print("\nВ тексте не найдено HEX-цветов")
    print()


def mode_url_validation():
    """Режим 3: загрузить страницу по URL и извлечь HEX-цвета."""
    print("\n--- Проверка URL на HEX-цвета ---")
    print("Введите URL (например, https://example.com) или 'назад' чтобы вернуться")
    url = input("Введите URL: ").strip()

    if not url or url.lower() == 'назад':
        return

    # Проверка корректности URL: должна быть схема http/https и ненулевой netloc
    parsed = urlparse(url)
    if parsed.scheme not in ('http', 'https') or not parsed.netloc:
        print("\nНекорректный URL. Убедитесь, что адрес начинается с http:// или https:// и содержит домен.")
        return

    try:
        colors = get_hex_colors_from_url(url)
    except Exception as e:
        print(f"\nОшибка при загрузке URL: {e}")
        return

    if colors:
        print(f"\nНайдено {len(colors)} HEX-цветов на странице:")
        for i, color in enumerate(colors, 1):
            print(f"  {i}. {color}")
    else:
        print("\nНа странице не найдено HEX-цветов")
    print()


def mode_file_validation():
    """Режим 4: Валидация из файла."""
    print("\n--- Цвета из файла ---")
    file_path = input("Введите путь к файлу (по умолчанию: test_file.txt): ").strip()
    
    if not file_path:
        file_path = "test_file.txt"
    
    try:
        colors = get_hex_colors_from_file(file_path)
        
        if colors:
            print(f"\nНайдено {len(colors)} HEX-цветов в файле '{file_path}':")
            for i, color in enumerate(colors, 1):
                if i <= 10:
                    print(f"  {i}. {color}")
                elif i == 11:
                    print(f"  ... и ещё {len(colors) - 10}")
                    break
        else:
            print(f"\nВ файле '{file_path}' не найдено HEX-цветов")
    except FileNotFoundError:
        print(f"\nОшибка: Файл '{file_path}' не найден")
    except Exception as e:
        print(f"\nОшибка: {e}")
    print()


def show_examples():
    """Режим 4: Показать примеры."""
    print("\n" + "=" * 60)
    print("ПРИМЕРЫ HEX-ЦВЕТОВ")
    print("=" * 60)
    
    examples = {
        "Допустимые 3-значные цвета": [
            "#fff - белый",
            "#000 - чёрный",
            "#abc - светло-голубой",
            "#123 - тёмный цвет"
        ],
        "Допустимые 6-значные цвета": [
            "#ffffff - белый",
            "#000000 - чёрный",
            "#1a2b3c - оттенок синего",
            "#abcdef - светлый оттенок",
            "#f0f0f0 - почти белый",
            "#ff0000 - красный",
            "#00ff00 - зелёный",
            "#0000ff - синий"
        ],
        "Недопустимые цвета": [
            "fff - нет символа '#'",
            "#ff - слишком короткий",
            "#fffffff - слишком длинный",
            "#ggg - недопустимые символы",
            "#xyz - недопустимые символы"
        ]
    }
    
    for category, colors in examples.items():
        print(f"\n{category}:")
        for color in colors:
            print(f"  • {color}")
    
    print()


def interactive_loop():
    """Основной интерактивный цикл."""
    print("\n" + "=" * 60)
    print(" " * 15 + "ПРОВЕРКА HEX-ЦВЕТОВ")
    print(" " * 15 + "ИНТЕРАКТИВНЫЙ РЕЖИМ")
    print("=" * 60)
    
    while True:
        show_menu()
        choice = input("Выберите опцию (1-6): ").strip()
        
        if choice == '1':
            mode_single_validation()
        elif choice == '2':
            mode_multiple_validation()
        elif choice == '3':
            mode_url_validation()
        elif choice == '4':
            mode_file_validation()
        elif choice == '5':
            show_examples()
        elif choice == '6':
            print("\nСпасибо за использование ПРОВЕРКИ HEX-ЦВЕТОВ!")
            print("До свидания!\n")
            break
        else:
            print("\nНеверный вариант. Выберите 1-6\n")


if __name__ == "__main__":
    interactive_loop()
