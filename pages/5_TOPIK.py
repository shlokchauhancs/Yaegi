"""TOPIK Mock — vocabulary + grammar tests in TOPIK I style."""
from __future__ import annotations

import json
from pathlib import Path

import streamlit as st

from core.config import today_ist
from core.content import load_words
from core.services import get_store
from core.ui import inject_theme

if "user" not in st.session_state:
    st.switch_page("app.py")
    st.stop()

st.set_page_config(page_title="Yaegi — TOPIK Mock", layout="centered")
inject_theme()

user = st.session_state["user"]

ROOT = Path(__file__).resolve().parent.parent
MOCKS_DIR = ROOT / "data" / "mocks"
WORDS_CSV = ROOT / "data" / "words.csv"


@st.cache_data
def load_mocks() -> list[dict]:
    if not MOCKS_DIR.exists():
        return []
    out = []
    for p in sorted(MOCKS_DIR.glob("*.json")):
        try:
            out.append(json.loads(p.read_text(encoding="utf-8")))
        except Exception:
            continue
    return out


st.title("TOPIK Mock")
st.caption("Practice TOPIK-style questions. Score and see what to review.")

mocks = load_mocks()
if not mocks:
    st.info(
        "No mock tests yet. Add JSON files to `data/mocks/` — "
        "each is a list of multiple-choice questions."
    )
    st.stop()

mock = mocks[0]
st.subheader(mock.get("title", "Mock test"))
st.caption(f"{len(mock['questions'])} questions · TOPIK {mock.get('level', 'I')} style")

with st.form("topik_form"):
    answers = []
    for i, q in enumerate(mock["questions"]):
        st.markdown(f"**Q{i + 1}.** {q['prompt']}")
        ans = st.radio(
            f"answer_{i}",
            q["options"],
            index=None,
            key=f"topik_{i}",
            label_visibility="collapsed",
        )
        answers.append(ans)
    submitted = st.form_submit_button("Submit")

if submitted:
    correct = 0
    for i, (q, a) in enumerate(zip(mock["questions"], answers)):
        if a == q["answer"]:
            correct += 1
            st.success(f"Q{i+1}: ✓")
        else:
            st.error(f"Q{i+1}: ✗ Correct: **{q['answer']}**")
    total = len(mock["questions"])
    pct = round(100 * correct / total)
    st.markdown(f"### Score: **{correct} / {total}** ({pct}%)")
    if pct >= 60:
        st.success(f"TOPIK {mock.get('level', 'I')} equivalent: pass")
    else:
        st.warning("Below TOPIK pass threshold — review the words and grammar in this test.")   