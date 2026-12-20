from dataclasses import dataclass


@dataclass
class Workout:
    """Одна запись в дневнике тренировок."""
    id: int
    date: str      # дата в формате ГГГГ-ММ-ДД
    kind: str      # вид тренировки, например "бег"
    minutes: int   # длительность в минутах
    note: str = ""
