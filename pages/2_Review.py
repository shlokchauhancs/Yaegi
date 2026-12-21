"""Review page — the daily SRS loop (blueprint §5.2, §9)."""
from __future__ import annotations

from pathlib import Path

import streamlit as st

from core.auth import now_ist_iso
from core.config import NEW_PER_DAY, REVIEW_CAP, today_ist
from core.content import load_words
from core.scheduler import build_queue
from core.services import flush_progress, get_store
from core.srs import CardState, update

if "user" not in st.session_state:
    st.switch_page("app.py")
    st.stop()

st.set_page_config(page_title="Yaegi — Review", layout="centered")

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "words.csv"


@st.cache_data
def _load_words():
    return load_words(DATA_PATH)


# --- first-run init -------------------------------------------------------

user = st.session_state["user"]

if "progress" not in st.session_state:
    try:
        st.session_state["progress"] = get_store().load_progress(user.user_id)
    except Exception as e:  # noqa: BLE001
        st.session_state["progress"] = {}
        st.session_state["save_error"] = f"Could not load progress: {e}"
    st.session_state["dirty"] = {}
    st.session_state["log_buffer"] = []
    st.session_state["reviews_since_flush"] = 0

if "requeued" not in st.session_state:
    st.session_state["requeued"] = set()

# Flush any dirty data left from a previous page (page-change flush)
if st.session_state.get("dirty") or st.session_state.get("log_buffer"):
    flush_progress()

# --- build the queue once per session ------------------------------------

words = _load_words()
words_by_id = {w.id: w for w in words}

if "queue" not in st.session_state or st.session_state["queue"] is None:
    st.session_state["queue"] = build_queue(
        words,
        st.session_state["progress"],
        today_ist(),
        NEW_PER_DAY,
        REVIEW_CAP,
        user.hangul_passed,
    )

queue = st.session_state["queue"]

# --- render --------------------------------------------------------------

st.title("Review")

if not user.hangul_passed and not queue:
    st.warning(
        "Hangul gate not passed yet. Pass the 20-question quiz to unlock vocabulary."
    )
    if st.button("Go to Hangul →"):
        st.switch_page("pages/1_Hangul.py")
    st.stop()

if not queue:
    flush_progress()  # save any stragglers on session end
    st.success("Done for today.")
    future = [
        s.due for s in st.session_state["progress"].values()
        if s.due > today_ist()
    ]
    if future:
        st.info(f"Next due: {min(future).isoformat()}")
    if st.button("Back to home"):
        st.switch_page("app.py")
    st.stop()

st.caption(f"{len(queue)} card(s) left this session")

card_id = queue[0]
card = words_by_id[card_id]
state = st.session_state["progress"].get(card_id)
is_new = state is None

# --- card front ----------------------------------------------------------

st.markdown(
    f"<div style='font-size:64px; text-align:center; margin:48px 0'>{card.korean}</div>",
    unsafe_allow_html=True,
)

revealed_key = f"revealed_{card_id}"
if not st.session_state.get(revealed_key):
    if st.button("Reveal", type="primary", use_container_width=True):
        st.session_state[revealed_key] = True
        st.rerun()
    st.stop()

# --- revealed ------------------------------------------------------------

st.markdown(f"**{card.romanization}** — {card.english}")
st.markdown(f"हिन्दी: **{card.hindi}**")

if not card.verified:
    st.warning("⚠ Unverified — not yet checked by a teacher or dictionary.")

st.markdown("### Rate your recall")
cols = st.columns(4)
RATINGS = [("Forgot", 1), ("Hard", 3), ("Good", 4), ("Easy", 5)]

rated = None
for col, (label, q) in zip(cols, RATINGS):
    with col:
        if st.button(label, use_container_width=True, key=f"rate_{card_id}_{q}"):
            rated = q

if rated is not None:
    today = today_ist()
    start = CardState(0, 0, 2.5, today) if is_new else state
    new_state = update(start, rated, today)

    st.session_state["progress"][card_id] = new_state

    dirty = st.session_state.get("dirty") or {}
    dirty[card_id] = new_state
    st.session_state["dirty"] = dirty

    log = st.session_state.get("log_buffer") or []
    log.append([user.user_id, card_id, str(rated), now_ist_iso()])
    st.session_state["log_buffer"] = log

    if rated < 3 and card_id not in st.session_state["requeued"]:
        st.session_state["requeued"].add(card_id)
        queue.append(card_id)

    queue.pop(0)
    st.session_state["queue"] = queue
    st.session_state.pop(revealed_key, None)

    st.session_state["reviews_since_flush"] = (
        st.session_state.get("reviews_since_flush", 0) + 1
    )
    if st.session_state["reviews_since_flush"] >= 5:
        flush_progress()

    st.rerun()

# --- footer --------------------------------------------------------------

st.divider()
if st.button("Save and exit"):
    flush_progress()
    st.switch_page("app.py")

if st.session_state.get("save_error"):
    st.error(f"Could not save to Sheet: {st.session_state['save_error']}")