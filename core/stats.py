"""Progress stats. Pure functions on dates — no I/O, no Streamlit."""
from __future__ import annotations

from datetime import date, timedelta
from typing import Iterable


def compute_streak(dates: Iterable[date], today: date) -> int:
    """Consecutive days with at least one review, counting back from today.

    - Today has a review: count today backwards.
    - Today doesn't but yesterday does: streak is still alive (day isn't over).
    - Otherwise: 0.
    """
    days = set(dates)
    if today in days:
        cursor = today
    elif today - timedelta(days=1) in days:
        cursor = today - timedelta(days=1)
    else:
        return 0
    streak = 0
    while cursor in days:
        streak += 1
        cursor -= timedelta(days=1)
    return streak