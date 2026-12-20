from datetime import date

import pytest

from models import Workout


@pytest.fixture
def sample():
    """Небольшой набор тренировок. Для каждого теста создаётся заново."""
    return [
        Workout(1, "2026-12-01", "бег", 40, "утро"),
        Workout(2, "2026-12-03", "силовая", 60),
        Workout(3, "2026-12-05", "бег", 30),
        Workout(4, "2026-12-10", "йога", 50, "растяжка"),
    ]


@pytest.fixture
def today():
    """Фиксированная «сегодняшняя» дата, чтобы тесты не зависели от календаря."""
    return date(2026, 12, 20)
