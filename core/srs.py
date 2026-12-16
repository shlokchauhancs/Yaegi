"""SM-2 spaced repetition. Pure: no I/O, no Streamlit imports."""
from dataclasses import dataclass
from datetime import date, timedelta


@dataclass(frozen=True)
class CardState:
    reps: int          # successful repetitions in a row
    interval: int      # days until next review
    ease: float        # ease factor, starts at 2.5, floor 1.3
    due: date


def update(state: CardState, q: int, today: date) -> CardState:
    """Apply one rating q (0-5); return the new CardState."""
    if q < 3:
        reps, interval, ease = 0, 1, state.ease
    else:
        reps = state.reps + 1
        if reps == 1:
            interval = 1
        elif reps == 2:
            interval = 6
        else:
            interval = round(state.interval * state.ease)  # ease BEFORE this update
        ease = max(1.3, state.ease + 0.1 - (5 - q) * (0.08 + (5 - q) * 0.02))
    return CardState(reps, interval, ease, today + timedelta(days=interval))