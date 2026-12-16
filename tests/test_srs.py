"""The SM-2 contract: the 8 vectors from the blueprint §5.1."""
from datetime import date, timedelta

import pytest

from core.srs import CardState, update

TODAY = date(2026, 12, 16)

# (reps, interval, ease) start | q | (reps, interval, ease) expected
VECTORS = [
    ((0, 0, 2.5), 5, (1, 1, 2.6)),
    ((1, 1, 2.6), 5, (2, 6, 2.7)),
    ((2, 6, 2.7), 5, (3, 16, 2.8)),
    ((0, 0, 2.5), 4, (1, 1, 2.5)),
    ((0, 0, 2.5), 3, (1, 1, 2.36)),
    ((3, 16, 2.8), 2, (0, 1, 2.8)),
    ((0, 0, 1.3), 3, (1, 1, 1.3)),
    ((2, 6, 1.3), 4, (3, 8, 1.3)),
]


@pytest.mark.parametrize("start,q,expected", VECTORS)
def test_vector(start, q, expected):
    state = CardState(*start, due=TODAY)
    got = update(state, q, TODAY)
    assert (got.reps, got.interval) == (expected[0], expected[1])
    assert round(got.ease, 2) == expected[2]
    assert got.due == TODAY + timedelta(days=expected[1])