"""Streak logic. Pure, deterministic."""
from datetime import date, timedelta

from core.stats import compute_streak

TODAY = date(2026, 12, 22)
YESTERDAY = TODAY - timedelta(days=1)
TWO_AGO = TODAY - timedelta(days=2)
THREE_AGO = TODAY - timedelta(days=3)
LONG_AGO = TODAY - timedelta(days=10)


def test_empty_is_zero():
    assert compute_streak([], TODAY) == 0


def test_only_today_is_one():
    assert compute_streak([TODAY], TODAY) == 1


def test_three_days_including_today():
    assert compute_streak([TODAY, YESTERDAY, TWO_AGO], TODAY) == 3


def test_today_missing_but_yesterday_present():
    assert compute_streak([YESTERDAY, TWO_AGO], TODAY) == 2


def test_gap_breaks_streak():
    assert compute_streak([TODAY, THREE_AGO], TODAY) == 1


def test_old_days_only_is_zero():
    assert compute_streak([LONG_AGO, THREE_AGO], TODAY) == 0


def test_duplicates_dont_double_count():
    assert compute_streak([TODAY, TODAY, YESTERDAY, YESTERDAY], TODAY) == 2