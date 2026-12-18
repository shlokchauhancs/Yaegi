"""Daily queue rules from blueprint §5.2. Pure — no CSV, no Sheet, no Streamlit."""
from dataclasses import dataclass
from datetime import date , timedelta
import pytest

from core.scheduler import build_queue
from core.srs import CardState

TODAY = date(2026, 12, 18)
YESTERDAY = TODAY - timedelta(days=1)
TOMORROW = TODAY + timedelta(days=1)


@dataclass(frozen=True)
class FakeCard:
    """Only the attributes build_queue reads: id and unit."""
    id: str
    unit: int


def cs(due, reps=1, interval=1, ease=2.5):
    return CardState(reps=reps, interval=interval, ease=ease, due=due)


CARDS = [
    FakeCard("w006", 3),
    FakeCard("w002", 1),
    FakeCard("w001", 1),
    FakeCard("w004", 2),
    FakeCard("w003", 2),
    FakeCard("w005", 3),
]


# --- gate -----------------------------------------------------------------

def test_gate_closed_blocks_new_cards():
    assert build_queue(CARDS, {}, TODAY, 10, 100, False) == []


def test_gate_closed_keeps_reviews():
    progress = {"w001": cs(YESTERDAY), "w002": cs(YESTERDAY)}
    got = build_queue(CARDS, progress, TODAY, 10, 100, False)
    assert got == ["w001", "w002"]


def test_gate_passed_gives_new_cards():
    got = build_queue(CARDS, {}, TODAY, 10, 100, True)
    # unit then id: unit 1 (w001, w002), unit 2 (w003, w004), unit 3 (w005, w006)
    assert got == ["w001", "w002", "w003", "w004", "w005", "w006"]


# --- reviews --------------------------------------------------------------

def test_reviews_sorted_oldest_due_first():
    progress = {
        "w001": cs(TODAY),          # newest due
        "w002": cs(YESTERDAY),      # oldest due
        "w003": cs(TODAY - timedelta(days=5)),
    }
    got = build_queue(CARDS, progress, TODAY, 10, 100, False)
    assert got == ["w003", "w002", "w001"]


def test_reviews_capped():
    progress = {f"w00{i}": cs(YESTERDAY) for i in range(1, 7)}
    got = build_queue(CARDS, progress, TODAY, 10, 2, False)
    assert len(got) == 2


def test_future_cards_are_not_due():
    progress = {"w001": cs(TOMORROW)}
    got = build_queue(CARDS, progress, TODAY, 10, 100, False)
    assert got == []


def test_due_today_is_included():
    progress = {"w001": cs(TODAY)}
    assert build_queue(CARDS, progress, TODAY, 10, 100, False) == ["w001"]


def test_same_due_date_tiebreaks_by_id():
    progress = {"w002": cs(YESTERDAY), "w001": cs(YESTERDAY)}
    got = build_queue(CARDS, progress, TODAY, 10, 100, False)
    assert got == ["w001", "w002"]


# --- new cards ------------------------------------------------------------

def test_new_cards_capped_by_new_limit():
    got = build_queue(CARDS, {}, TODAY, 2, 100, True)
    assert got == ["w001", "w002"]


def test_seen_cards_are_not_new():
    # w001 already seen and not due → excluded from new, nothing else changes
    progress = {"w001": cs(TOMORROW)}
    got = build_queue(CARDS, progress, TODAY, 10, 100, True)
    assert got == ["w002", "w003", "w004", "w005", "w006"]


# --- combination ----------------------------------------------------------

def test_reviews_come_before_new():
    progress = {"w005": cs(YESTERDAY)}     # unit 3 card, due
    got = build_queue(CARDS, progress, TODAY, 2, 100, True)
    # review w005 first, then two new in unit/id order (w001, w002)
    assert got == ["w005", "w001", "w002"]


def test_review_cap_applies_before_new():
    progress = {f"w00{i}": cs(YESTERDAY) for i in range(1, 7)}   # all due
    got = build_queue(CARDS, progress, TODAY, 2, 2, True)
    # 2 reviews (capped), 2 new (all unseen here — wait, all are seen)
    assert len(got) == 2              # no new: every card is already in progress


def test_generator_input_is_safe():
    got = build_queue((c for c in CARDS), {}, TODAY, 10, 100, True)
    assert len(got) == 6