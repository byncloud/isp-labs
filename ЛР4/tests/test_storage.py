"""Тесты чтения и записи файла. Используются временные папки (tmp_path)
и моки, реальные файлы проекта не затрагиваются."""
import json
import os
from unittest import mock

import pytest

import storage
from models import Workout


@pytest.fixture
def path(tmp_path):
    return str(tmp_path / "workouts.json")


def write_raw(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


class TestSave:
    def test_save_and_load_roundtrip(self, path, sample):
        storage.save_workouts(path, sample)
        loaded, problems = storage.load_workouts(path)
        assert loaded == sample
        assert problems == []

    def test_save_creates_missing_folder(self, tmp_path, sample):
        path = str(tmp_path / "data" / "inner" / "w.json")
        storage.save_workouts(path, sample)
        assert os.path.exists(path)

    def test_save_leaves_no_temp_file(self, path, sample):
        storage.save_workouts(path, sample)
        assert not os.path.exists(path + ".tmp")

    def test_cyrillic_is_written_as_is(self, path, sample):
        storage.save_workouts(path, sample)
        with open(path, encoding="utf-8") as f:
            assert "силовая" in f.read()

    def test_save_empty_list(self, path):
        storage.save_workouts(path, [])
        assert storage.load_workouts(path) == ([], [])

    def test_save_error_is_raised(self, path, sample):
        with mock.patch("builtins.open", side_effect=PermissionError("нет доступа")):
            with pytest.raises(OSError):
                storage.save_workouts(path, sample)


class TestLoad:
    def test_missing_file_gives_empty_list(self, path):
        assert storage.load_workouts(path) == ([], [])

    def test_empty_file_gives_empty_list(self, path):
        write_raw(path, "   \n")
        assert storage.load_workouts(path) == ([], [])

    def test_broken_json_is_moved_aside(self, path):
        write_raw(path, "{ломаный файл")
        workouts, problems = storage.load_workouts(path)
        assert workouts == []
        assert len(problems) == 1
        assert os.path.exists(path + ".bad")
        assert not os.path.exists(path)

    def test_broken_json_when_rename_fails(self, path):
        write_raw(path, "{ломаный файл")
        with mock.patch("storage.os.replace", side_effect=OSError):
            workouts, problems = storage.load_workouts(path)
        assert workouts == []
        assert "пустого списка" in problems[0]

    def test_not_a_list_in_file(self, path):
        write_raw(path, '{"id": 1}')
        workouts, problems = storage.load_workouts(path)
        assert workouts == []
        assert len(problems) == 1

    def test_bad_records_are_skipped(self, path):
        records = [
            {"id": 1, "date": "2026-12-01", "kind": "бег", "minutes": 30},
            {"id": 2, "date": "не дата", "kind": "бег", "minutes": 30},
            {"id": 3, "kind": "бег", "minutes": 30},
            {"id": 4, "date": "2026-12-02", "kind": "", "minutes": 30},
            {"id": 5, "date": "2026-12-02", "kind": "бег", "minutes": -1},
            {"id": "6", "date": "2026-12-02", "kind": "бег", "minutes": 30},
            "строка вместо записи",
        ]
        write_raw(path, json.dumps(records, ensure_ascii=False))
        workouts, problems = storage.load_workouts(path)
        assert [w.id for w in workouts] == [1]
        assert len(problems) == 6

    def test_duplicate_id_is_skipped(self, path):
        records = [
            {"id": 1, "date": "2026-12-01", "kind": "бег", "minutes": 30},
            {"id": 1, "date": "2026-12-02", "kind": "йога", "minutes": 40},
        ]
        write_raw(path, json.dumps(records, ensure_ascii=False))
        workouts, problems = storage.load_workouts(path)
        assert len(workouts) == 1
        assert "повторяется" in problems[0]

    def test_note_is_optional(self, path):
        write_raw(path, '[{"id": 1, "date": "2026-12-01", "kind": "Бег", "minutes": 30}]')
        workouts, _ = storage.load_workouts(path)
        assert workouts == [Workout(1, "2026-12-01", "бег", 30, "")]

    def test_read_error_is_reported(self, path):
        write_raw(path, "[]")
        with mock.patch("builtins.open", side_effect=OSError("диск недоступен")):
            workouts, problems = storage.load_workouts(path)
        assert workouts == []
        assert "не удалось прочитать" in problems[0]
