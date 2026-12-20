"""Консольный интерфейс: меню, ввод и вывод."""
from datetime import date

import logic
from storage import load_workouts, save_workouts

MENU = """
=== Дневник тренировок ===
1. Показать все тренировки
2. Добавить тренировку
3. Найти по виду
4. Показать за период
5. Статистика по видам
6. Удалить тренировку
0. Выйти"""


def ask_text(prompt):
    return input(prompt).strip()


def ask_int(prompt):
    """Спрашивает число, пока пользователь не введёт целое."""
    while True:
        text = input(prompt).strip()
        try:
            return int(text)
        except ValueError:
            print("Нужно ввести целое число.")


def ask_date(prompt, default=None):
    """Спрашивает дату. Пустой ввод означает значение по умолчанию."""
    while True:
        text = input(prompt).strip()
        if not text and default:
            return default
        try:
            logic.parse_date(text)
            return text
        except ValueError as e:
            print(f"Ошибка: {e}.")


def print_workouts(workouts):
    if not workouts:
        print("Ничего не найдено.")
        return
    print(f"{'№':>3}  {'Дата':<10}  {'Вид':<22}  {'Время':<10}  Заметка")
    for w in workouts:
        print(f"{w.id:>3}  {logic.format_date(w.date):<10}  {w.kind.capitalize():<22}  "
              f"{logic.format_minutes(w.minutes):<10}  {w.note}")
    print(f"Всего: {len(workouts)}, время: {logic.format_minutes(logic.total_minutes(workouts))}")


def save_or_warn(path, workouts):
    try:
        save_workouts(path, workouts)
        return True
    except OSError as e:
        print(f"Не удалось сохранить файл: {e}")
        return False


def add_action(workouts, path):
    today = date.today().strftime("%d.%m.%Y")
    day = ask_date(f"Дата (Enter = сегодня, {today}): ", default=today)
    kind = ask_text("Вид тренировки: ")
    minutes = ask_int("Длительность, минут: ")
    note = ask_text("Заметка (можно пропустить): ")
    try:
        w = logic.add_workout(workouts, day, kind, minutes, note)
    except ValueError as e:
        print(f"Не добавлено: {e}.")
        return
    if save_or_warn(path, workouts):
        print(f"Добавлено, номер {w.id}.")


def find_action(workouts):
    text = ask_text("Что искать (часть названия вида): ")
    try:
        print_workouts(logic.find_by_kind(workouts, text))
    except ValueError as e:
        print(f"Ошибка: {e}.")


def period_action(workouts):
    start = ask_date("С даты: ")
    end = ask_date("По дату: ")
    try:
        found = logic.filter_by_period(workouts, start, end)
    except ValueError as e:
        print(f"Ошибка: {e}.")
        return
    print_workouts(logic.sort_workouts(found))


def stats_action(workouts):
    stats = logic.stats_by_kind(workouts)
    if not stats:
        print("Данных пока нет.")
        return
    for kind, item in stats.items():
        print(f"{kind.capitalize():<22} раз: {item['count']:<3} "
              f"всего: {logic.format_minutes(item['minutes'])}")
    print(f"Итого: {logic.format_minutes(logic.total_minutes(workouts))}")


def delete_action(workouts, path):
    workout_id = ask_int("Номер тренировки для удаления: ")
    try:
        removed = logic.remove_workout(workouts, workout_id)
    except ValueError as e:
        print(f"Ошибка: {e}.")
        return
    if save_or_warn(path, workouts):
        print(f"Удалена тренировка: {removed.kind}, {logic.format_date(removed.date)}.")


def run(path):
    workouts, problems = load_workouts(path)
    for p in problems:
        print(f"Предупреждение: {p}")
    try:
        while True:
            print(MENU)
            choice = input("Выберите пункт: ").strip()
            if choice == "1":
                print_workouts(logic.sort_workouts(workouts))
            elif choice == "2":
                add_action(workouts, path)
            elif choice == "3":
                find_action(workouts)
            elif choice == "4":
                period_action(workouts)
            elif choice == "5":
                stats_action(workouts)
            elif choice == "6":
                delete_action(workouts, path)
            elif choice == "0":
                break
            else:
                print("Нет такого пункта, введите число от 0 до 6.")
    except (EOFError, KeyboardInterrupt):
        print()
    save_or_warn(path, workouts)  # сохраняем при любом выходе
    print("Данные сохранены. До свидания!")
