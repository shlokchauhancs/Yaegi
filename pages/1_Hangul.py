"""Hangul: letter tables, then the 20-question quiz gate (blueprint §5.3)."""
from __future__ import annotations

from dataclasses import replace
from pathlib import Path
from random import Random

import streamlit as st

from core.config import PASS_MARK
from core.content import load_hangul
from core.hangul_quiz import grade, make_quiz
from core.services import get_store

st.set_page_config(page_title="Yaegi — Hangul", layout="centered")

if "user" not in st.session_state:
    st.switch_page("app.py")
    st.stop()

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "hangul.csv"
SECTIONS = [
    ("consonant", "Consonants (14)"),
    ("double", "Double consonants (5)"),
    ("vowel", "Vowels (10)"),
    ("compound", "Compound vowels (11)"),
    ("batchim", "Batchim — final sounds (7)"),
]


@st.cache_data
def _load():
    return load_hangul(DATA_PATH)


items = _load()
user = st.session_state["user"]

st.title("Hangul")
st.caption("Read the letter tables, then pass the quiz with 90% or more to unlock vocabulary.")

with st.expander("Letter tables", expanded=True):
    for kind, title in SECTIONS:
        rows = [it for it in items if it.type == kind]
        st.subheader(title)
        lines = ["| Char | Roman | Hindi | Note |", "|---|---|---|---|"]
        for it in rows:
            note = (it.note or "").replace("|", "/")
            mark = "✓" if it.verified else "⚠"
            lines.append(
                f"| {it.char} | {it.romanization} | {it.hindi_anchor} | {note} {mark} |"
            )
        st.markdown("\n".join(lines))
    st.caption("⚠ = draft, Hindi anchors not yet verified")

st.divider()

# --- already passed -------------------------------------------------------

if user.hangul_passed:
    pct = st.session_state.pop("hangul_passed_pct", None)
    if pct is not None:
        st.success(f"Passed with {pct}%. Vocabulary unlocked.")
        st.balloons()
    else:
        st.success("Hangul passed — vocabulary unlocked.")
    err = st.session_state.pop("hangul_save_error", None)
    if err:
        st.warning(f"Could not write to the Sheet (saved in this session only): {err}")
    if st.button("Go to Review →"):
        st.switch_page("pages/2_Review.py")
    st.stop()

# --- quiz -----------------------------------------------------------------

if "hangul_quiz" not in st.session_state:
    st.session_state["hangul_quiz"] = make_quiz(items, Random(), n=20)

quiz = st.session_state["hangul_quiz"]

st.subheader("Quiz — 20 questions")
st.caption(f"Answer all 20, then submit. {int(round(PASS_MARK * 100))}% (18/20) to pass.")

with st.form("hangul_quiz_form"):
    for i, q in enumerate(quiz, start=1):
        if q.kind == "char_to_rom":
            st.markdown(
                f"**{i}.** <span style='font-size:26px'>{q.prompt}</span>",
                unsafe_allow_html=True,
            )
        else:
            st.markdown(f"**{i}.** `{q.prompt}`")
        st.radio(
            f"q{i}",
            q.options,
            index=None,
            key=f"hangul_q_{i}",
            label_visibility="collapsed",
        )
    submitted = st.form_submit_button("Submit answers")

if submitted:
    answers = [st.session_state.get(f"hangul_q_{i}") for i in range(1, len(quiz) + 1)]
    score = grade(quiz, answers)
    pct = round(score * 100)

    if score >= PASS_MARK:
        try:
            get_store().update_user(user.user_id, hangul_passed="TRUE")
        except Exception as e:  # noqa: BLE001
            st.session_state["hangul_save_error"] = str(e)
        st.session_state["hangul_passed_pct"] = pct
        st.session_state["user"] = replace(user, hangul_passed=True)
        st.rerun()

    st.error(f"You scored {pct}%. Need {int(round(PASS_MARK * 100))}% to pass — try again.")
    if st.button("New quiz"):
        for k in [k for k in st.session_state if str(k).startswith("hangul_q_")]:
            del st.session_state[k]
        st.session_state.pop("hangul_quiz", None)
        st.rerun()