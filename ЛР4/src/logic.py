"""Бизнес-логика дневника тренировок.

Здесь нет ни input()/print(), ни работы с файлами: функции получают данные
через аргументы и возвращают результат. Поэтому их удобно тестировать.
"""
from datetime import date, datetime

from models import Workout

MAX_MINUTES = 600   # дольше 10 часов считаем ошибкой ввода
MAX_KIND_LEN = 30
MAX_NOTE_LEN = 100


def parse_date(text):
    """Переводит строку ДД.ММ.ГГГГ или ГГГГ-ММ-ДД в date."""
    text = str(text).strip()
    for fmt in ("%d.%m.%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            pass
    raise ValueError("дата должна быть в формате ДД.ММ.ГГГГ")


def format_date(iso_date):
    """2026-12-05 -> 05.12.2026"""
    return parse_date(iso_date).strftime("%d.%m.%Y")


def normalize_kind(kind):
    """Убирает лишние пробелы и приводит вид тренировки к нижнему регистру."""
    kind = " ".join(str(kind).split()).lower()
    if not kind:
        raise ValueError("вид тренировки не может быть пустым")
    if len(kind) > MAX_KIND_LEN:
        raise ValueError(f"вид тренировки длиннее {MAX_KIND_LEN} символов")
    return kind


def check_minutes(minutes):
    """Проверяет длительность: целое число от 1 до MAX_MINUTES."""
    if isinstance(minutes, bool) or not isinstance(minutes, int):
        raise ValueError("длительность должна быть целым числом")
    if minutes <= 0:
        raise ValueError("длительность должна быть больше нуля")
    if minutes > MAX_MINUTES:
        raise ValueError(f"длительность больше {MAX_MINUTES} минут")
    return minutes


def format_minutes(minutes):
    """90 -> '1 ч 30 мин', 45 -> '45 мин'"""
    hours, mins = divmod(minutes, 60)
    if hours == 0:
        return f"{mins} мин"
    if mins == 0:
        return f"{hours} ч"
    return f"{hours} ч {mins} мин"


def add_workout(workouts, date_text, kind, minutes, note="", today=None):
    """Добавляет тренировку в список и возвращает её.

    Ошибки (ValueError): неверная дата, дата в будущем, пустой вид,
    неверная длительность, слишком длинная заметка, дубликат.
    """
    today = today or date.today()
    day = parse_date(date_text)
    if day > today:
        raise ValueError("дата тренировки не может быть в будущем")
    kind = normalize_kind(kind)
    minutes = check_minutes(minutes)
    note = str(note).strip()
    if len(note) > MAX_NOTE_LEN:
        raise ValueError(f"заметка длиннее {MAX_NOTE_LEN} символов")

    iso = day.isoformat()
    # дубликат: такая же дата, вид и длительность уже есть
    seen = {(w.date, w.kind, w.minutes) for w in workouts}
    if (iso, kind, minutes) in seen:
        raise ValueError("такая тренировка уже записана")

    new_id = max((w.id for w in workouts), default=0) + 1
    workout = Workout(new_id, iso, kind, minutes, note)
    workouts.append(workout)
    return workout


def remove_workout(workouts, workout_id):
    """Удаляет тренировку по номеру и возвращает её."""
    for i, w in enumerate(workouts):
        if w.id == workout_id:
            return workouts.pop(i)
    raise ValueError(f"тренировки с номером {workout_id} нет")


def find_by_kind(workouts, text):
    """Ищет тренировки, в названии вида которых есть введённый текст."""
    text = str(text).strip().lower()
    if not text:
        raise ValueError("пустой поисковый запрос")
    return [w for w in workouts if text in w.kind]


def filter_by_period(workouts, start_text, end_text):
    """Тренировки с даты start по дату end включительно."""
    start = parse_date(start_text).isoformat()
    end = parse_date(end_text).isoformat()
    if start > end:
        raise ValueError("начало периода позже его конца")
    return [w for w in workouts if start <= w.date <= end]


def sort_workouts(workouts, by="date", reverse=False):
    """Возвращает отсортированную копию списка (исходный не меняется)."""
    keys = {
        "date": lambda w: (w.date, w.id),
        "minutes": lambda w: (w.minutes, w.id),
        "kind": lambda w: (w.kind, w.date),
    }
    if by not in keys:
        raise ValueError("сортировать можно по date, minutes или kind")
    return sorted(workouts, key=keys[by], reverse=reverse)


def total_minutes(workouts):
    """Суммарное время всех тренировок в списке."""
    return sum(w.minutes for w in workouts)


def stats_by_kind(workouts):
    """Статистика по видам: {вид: {'count': сколько раз, 'minutes': всего минут}}.

    Виды идут от самого «долгого» к самому короткому.
    """
    stats = {}
    for w in workouts:
        item = stats.setdefault(w.kind, {"count": 0, "minutes": 0})
        item["count"] += 1
        item["minutes"] += w.minutes
    ordered = sorted(stats.items(), key=lambda p: (-p[1]["minutes"], p[0]))
    return dict(ordered)
