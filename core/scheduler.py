"""Daily queue builder. Pure: no I/O, no Streamlit imports."""
from __future__ import annotations

from datetime import date
from typing import Iterable, Mapping

from core.srs import CardState


def build_queue(
    cards: Iterable,
    progress: Mapping[str, CardState],
    today: date,
    new_limit: int,
    review_cap: int,
    hangul_passed: bool,
) -> list[str]:
    """Build today's queue as an ordered list of card ids.

    Order: due reviews (oldest due first, capped at review_cap),
    then unseen cards by (unit, id) up to new_limit — only if the gate passed.
    """
    cards = list(cards)                     # safe if a generator is passed
    seen = set(progress)

    due = [c for c in cards if c.id in progress and progress[c.id].due <= today]
    due.sort(key=lambda c: (progress[c.id].due, c.id))
    reviews = due[:review_cap]

    if not hangul_passed:
        return [c.id for c in reviews]

    unseen = [c for c in cards if c.id not in seen]
    unseen.sort(key=lambda c: (c.unit, c.id))
    new = unseen[:new_limit]

    return [c.id for c in reviews] + [c.id for c in new]