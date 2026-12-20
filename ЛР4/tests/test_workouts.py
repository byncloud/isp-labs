"""Тесты работы со списком тренировок: добавление, удаление, поиск, статистика."""
import pytest

import logic
from models import Workout


class TestAdd:
    def test_add_to_empty_list_gets_id_1(self, today):
        workouts = []
        w = logic.add_workout(workouts, "01.12.2026", "бег", 30, today=today)
        assert w.id == 1
        assert workouts == [w]

    def test_id_is_max_plus_one(self, sample, today):
        w = logic.add_workout(sample, "11.12.2026", "плавание", 45, today=today)
        assert w.id == 5
        assert len(sample) == 5

    def test_data_is_normalized(self, today):
        workouts = []
        w = logic.add_workout(workouts, "2026-12-01", "  Бег ", 30, "  утром ", today=today)
        assert (w.date, w.kind, w.note) == ("2026-12-01", "бег", "утром")

    def test_today_is_allowed(self, today):
        w = logic.add_workout([], "20.12.2026", "бег", 30, today=today)
        assert w.date == "2026-12-20"

    def test_future_date_raises(self, today):
        workouts = []
        with pytest.raises(ValueError):
            logic.add_workout(workouts, "21.12.2026", "бег", 30, today=today)
        assert workouts == []

    def test_duplicate_raises_and_list_not_changed(self, sample, today):
        with pytest.raises(ValueError):
            logic.add_workout(sample, "01.12.2026", "Бег", 40, today=today)
        assert len(sample) == 4

    def test_same_day_and_kind_but_other_duration_is_ok(self, sample, today):
        logic.add_workout(sample, "01.12.2026", "бег", 41, today=today)
        assert len(sample) == 5

    @pytest.mark.parametrize("kind", ["", "   "])
    def test_empty_kind_raises(self, kind, today):
        with pytest.raises(ValueError):
            logic.add_workout([], "01.12.2026", kind, 30, today=today)

    @pytest.mark.parametrize("minutes", [0, -5, 601, "30", 2.5])
    def test_bad_minutes_raise(self, minutes, today):
        with pytest.raises(ValueError):
            logic.add_workout([], "01.12.2026", "бег", minutes, today=today)

    def test_bad_date_raises(self, today):
        with pytest.raises(ValueError):
            logic.add_workout([], "вчера", "бег", 30, today=today)

    def test_too_long_note_raises(self, today):
        with pytest.raises(ValueError):
            logic.add_workout([], "01.12.2026", "бег", 30, "а" * 101, today=today)

    def test_default_today_is_used(self):
        # без аргумента today берётся настоящая дата, будущая дата всё равно запрещена
        with pytest.raises(ValueError):
            logic.add_workout([], "01.01.2999", "бег", 30)


class TestRemove:
    def test_remove_existing(self, sample):
        removed = logic.remove_workout(sample, 2)
        assert removed.kind == "силовая"
        assert [w.id for w in sample] == [1, 3, 4]

    def test_remove_missing_raises(self, sample):
        with pytest.raises(ValueError):
            logic.remove_workout(sample, 99)
        assert len(sample) == 4

    def test_remove_from_empty_list_raises(self):
        with pytest.raises(ValueError):
            logic.remove_workout([], 1)

    def test_remove_the_only_item(self):
        workouts = [Workout(1, "2026-12-01", "бег", 30)]
        logic.remove_workout(workouts, 1)
        assert workouts == []

    def test_ids_are_not_reused_after_removing_from_middle(self, sample, today):
        logic.remove_workout(sample, 2)
        w = logic.add_workout(sample, "12.12.2026", "плавание", 30, today=today)
        assert w.id == 5


class TestFindByKind:
    def test_find_part_of_name(self, sample):
        assert [w.id for w in logic.find_by_kind(sample, "бе")] == [1, 3]

    def test_search_ignores_case(self, sample):
        assert len(logic.find_by_kind(sample, " БЕГ ")) == 2

    def test_nothing_found(self, sample):
        assert logic.find_by_kind(sample, "теннис") == []

    def test_empty_query_raises(self, sample):
        with pytest.raises(ValueError):
            logic.find_by_kind(sample, "  ")

    def test_empty_collection(self):
        assert logic.find_by_kind([], "бег") == []

    def test_single_element(self):
        workouts = [Workout(1, "2026-12-01", "йога", 30)]
        assert logic.find_by_kind(workouts, "йога") == workouts


class TestFilterByPeriod:
    def test_bounds_are_inclusive(self, sample):
        found = logic.filter_by_period(sample, "03.12.2026", "10.12.2026")
        assert [w.id for w in found] == [2, 3, 4]

    def test_one_day_period(self, sample):
        found = logic.filter_by_period(sample, "05.12.2026", "05.12.2026")
        assert [w.id for w in found] == [3]

    def test_no_workouts_in_period(self, sample):
        assert logic.filter_by_period(sample, "01.01.2026", "31.01.2026") == []

    def test_start_after_end_raises(self, sample):
        with pytest.raises(ValueError):
            logic.filter_by_period(sample, "10.12.2026", "01.12.2026")

    def test_bad_date_raises(self, sample):
        with pytest.raises(ValueError):
            logic.filter_by_period(sample, "abc", "10.12.2026")

    def test_empty_collection(self):
        assert logic.filter_by_period([], "01.12.2026", "31.12.2026") == []


class TestSort:
    def test_by_date_is_default(self, sample):
        shuffled = [sample[2], sample[0], sample[3], sample[1]]
        assert [w.id for w in logic.sort_workouts(shuffled)] == [1, 2, 3, 4]

    def test_by_minutes_reverse(self, sample):
        result = logic.sort_workouts(sample, by="minutes", reverse=True)
        assert [w.minutes for w in result] == [60, 50, 40, 30]

    def test_by_kind(self, sample):
        result = logic.sort_workouts(sample, by="kind")
        assert [w.kind for w in result] == ["бег", "бег", "йога", "силовая"]

    def test_source_list_is_not_changed(self, sample):
        before = list(sample)
        logic.sort_workouts(sample, by="minutes")
        assert sample == before

    def test_unknown_key_raises(self, sample):
        with pytest.raises(ValueError):
            logic.sort_workouts(sample, by="color")

    def test_empty_and_single(self):
        assert logic.sort_workouts([]) == []
        one = [Workout(1, "2026-12-01", "бег", 30)]
        assert logic.sort_workouts(one) == one


class TestStats:
    def test_total_minutes(self, sample):
        assert logic.total_minutes(sample) == 180

    def test_total_minutes_of_empty_list(self):
        assert logic.total_minutes([]) == 0

    def test_stats_counts_and_sums(self, sample):
        stats = logic.stats_by_kind(sample)
        assert stats["бег"] == {"count": 2, "minutes": 70}
        assert stats["йога"] == {"count": 1, "minutes": 50}

    def test_stats_sorted_by_minutes_desc(self, sample):
        assert list(logic.stats_by_kind(sample)) == ["бег", "силовая", "йога"]

    def test_stats_of_empty_list(self):
        assert logic.stats_by_kind([]) == {}

    def test_stats_single_element(self):
        one = [Workout(1, "2026-12-01", "бег", 30)]
        assert logic.stats_by_kind(one) == {"бег": {"count": 1, "minutes": 30}}
