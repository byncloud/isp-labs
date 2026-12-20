"""Тесты функций проверки и форматирования данных."""
from datetime import date

import pytest

import logic


class TestParseDate:
    def test_dotted_format(self):
        assert logic.parse_date("05.12.2026") == date(2026, 12, 5)

    def test_iso_format(self):
        assert logic.parse_date("2026-12-05") == date(2026, 12, 5)

    def test_spaces_around_are_ignored(self):
        assert logic.parse_date("  05.12.2026 ") == date(2026, 12, 5)

    @pytest.mark.parametrize("text", ["", "abc", "32.01.2026", "2026/12/01", "5.13.2026"])
    def test_wrong_date_raises(self, text):
        with pytest.raises(ValueError):
            logic.parse_date(text)

    def test_format_date(self):
        assert logic.format_date("2026-12-05") == "05.12.2026"


class TestNormalizeKind:
    def test_lowercase_and_strip(self):
        assert logic.normalize_kind("  Бег ") == "бег"

    def test_inner_spaces_collapsed(self):
        assert logic.normalize_kind("Силовая    тренировка") == "силовая тренировка"

    @pytest.mark.parametrize("kind", ["", "   "])
    def test_empty_raises(self, kind):
        with pytest.raises(ValueError):
            logic.normalize_kind(kind)

    def test_too_long_raises(self):
        with pytest.raises(ValueError):
            logic.normalize_kind("а" * (logic.MAX_KIND_LEN + 1))

    def test_max_length_is_ok(self):
        assert len(logic.normalize_kind("а" * logic.MAX_KIND_LEN)) == logic.MAX_KIND_LEN


class TestCheckMinutes:
    @pytest.mark.parametrize("minutes", [1, 45, logic.MAX_MINUTES])
    def test_valid_values(self, minutes):
        assert logic.check_minutes(minutes) == minutes

    @pytest.mark.parametrize("minutes", [0, -10, logic.MAX_MINUTES + 1])
    def test_out_of_range_raises(self, minutes):
        with pytest.raises(ValueError):
            logic.check_minutes(minutes)

    @pytest.mark.parametrize("minutes", ["40", 4.5, None, True])
    def test_not_integer_raises(self, minutes):
        with pytest.raises(ValueError):
            logic.check_minutes(minutes)


@pytest.mark.parametrize("minutes, expected", [
    (0, "0 мин"),
    (45, "45 мин"),
    (60, "1 ч"),
    (90, "1 ч 30 мин"),
    (125, "2 ч 5 мин"),
])
def test_format_minutes(minutes, expected):
    assert logic.format_minutes(minutes) == expected
