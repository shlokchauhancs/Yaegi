"""Progress page — cards learned, reviews today, streak, per-unit counts."""
from __future__ import annotations

from datetime import date, datetime
from pathlib import Path

import streamlit as st

from core.config import today_ist
from core.content import load_words
from core.services import flush_progress, get_store
from core.stats import compute_streak

if "user" not in st.session_state:
    st.switch_page("app.py")
    st.stop()

st.set_page_config(page_title="Yaegi — Progress", layout="centered")

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "words.csv"


@st.cache_data
def _load_words():
    return load_words(DATA_PATH)


# Flush anything the Review page may have left dirty, then read fresh state.
flush_progress()

user = st.session_state["user"]
store = get_store()

try:
    log = store.load_log(user.user_id)
except Exception as e:  # noqa: BLE001
    st.error(f"Could not load log: {e}")
    log = []

progress = st.session_state.get("progress")
if progress is None:
    try:
        progress = store.load_progress(user.user_id)
        st.session_state["progress"] = progress
    except Exception as e:  # noqa: BLE001
        st.error(f"Could not load progress: {e}")
        progress = {}

today = today_ist()


def _parse_date(ts: str) -> date | None:
    try:
        return datetime.fromisoformat(ts).date()
    except ValueError:
        return None


log_dates = [d for d in (_parse_date(e["timestamp"]) for e in log) if d]
reviews_today = sum(1 for d in log_dates if d == today)
streak = compute_streak(log_dates, today)

st.title("Progress")

c1, c2, c3 = st.columns(3)
c1.metric("Cards learned", len(progress))
c2.metric("Reviews today", reviews_today)
c3.metric("Streak (days)", streak)

st.divider()

st.subheader("Hangul")
if user.hangul_passed:
    st.success("Passed — vocabulary unlocked.")
else:
    st.warning("Not passed yet.")
    if st.button("Go to Hangul →"):
        st.switch_page("pages/1_Hangul.py")

st.subheader("Vocabulary by unit")

words = _load_words()
seen_ids = set(progress)

units: dict[int, dict] = {}
for w in words:
    u = units.setdefault(w.unit, {"name": w.unit_name, "total": 0, "seen": 0})
    u["total"] += 1
    if w.id in seen_ids:
        u["seen"] += 1

lines = ["| Unit | Name | Seen |", "|---|---|---|"]
for unit_no in sorted(units):
    u = units[unit_no]
    lines.append(f"| {unit_no} | {u['name']} | {u['seen']} / {u['total']} |")
st.markdown("\n".join(lines))

st.divider()
if st.button("Back to home"):
    st.switch_page("app.py")