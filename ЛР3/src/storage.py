"""Чтение и запись файла с данными (формат JSON)."""
import json
import os

from logic import check_minutes, normalize_kind, parse_date
from models import Workout


def _record_to_workout(record):
    """Проверяет одну запись из файла и превращает её в Workout."""
    if not isinstance(record, dict):
        raise ValueError("запись не является объектом")
    for key in ("id", "date", "kind", "minutes"):
        if key not in record:
            raise ValueError(f"нет поля {key}")
    if isinstance(record["id"], bool) or not isinstance(record["id"], int):
        raise ValueError("id должен быть целым числом")
    day = parse_date(record["date"]).isoformat()
    kind = normalize_kind(record["kind"])
    minutes = check_minutes(record["minutes"])
    return Workout(record["id"], day, kind, minutes, str(record.get("note", "")))


def load_workouts(path):
    """Загружает тренировки из файла.

    Возвращает (список тренировок, список сообщений о проблемах).
    Если файла нет, список пустой. Битые записи пропускаются.
    """
    problems = []
    if not os.path.exists(path):
        return [], problems
    try:
        with open(path, "r", encoding="utf-8") as f:
            raw = f.read()
    except OSError as e:
        return [], [f"не удалось прочитать файл: {e}"]
    if not raw.strip():
        return [], problems  # пустой файл, начинаем с нуля

    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        # сохраняем испорченный файл рядом, чтобы не потерять его при записи
        bad_path = path + ".bad"
        try:
            os.replace(path, bad_path)
            problems.append(f"файл повреждён, он переименован в {os.path.basename(bad_path)}")
        except OSError:
            problems.append("файл повреждён, начинаем с пустого списка")
        return [], problems
    if not isinstance(data, list):
        return [], ["в файле ожидался список записей, начинаем с пустого списка"]

    workouts, used_ids = [], set()
    for number, record in enumerate(data, start=1):
        try:
            workout = _record_to_workout(record)
            if workout.id in used_ids:
                raise ValueError(f"повторяется id {workout.id}")
        except ValueError as e:
            problems.append(f"запись №{number} пропущена: {e}")
            continue
        used_ids.add(workout.id)
        workouts.append(workout)
    return workouts, problems


def save_workouts(path, workouts):
    """Записывает тренировки в файл. При ошибке выбрасывает OSError."""
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    data = [vars(w) for w in workouts]
    tmp_path = path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp_path, path)  # так файл не останется недописанным
