"""Today — the daily lesson: one note, one review, one exercise."""
from __future__ import annotations

import json
from pathlib import Path

import streamlit as st

from core.config import NEW_PER_DAY, REVIEW_CAP, today_ist
from core.content import load_words
from core.scheduler import build_queue
from core.services import get_store
from core.ui import inject_theme

if "user" not in st.session_state:
    st.switch_page("app.py")
    st.stop()

st.set_page_config(page_title="Yaegi — Today", layout="centered")
inject_theme()

user = st.session_state["user"]

if not user.hangul_passed:
    st.title("Today")
    st.warning("First, pass the Hangul quiz to unlock vocabulary and lessons.")
    if st.button("Go to Hangul →"):
        st.switch_page("pages/1_Hangul.py")
    st.stop()

ROOT = Path(__file__).resolve().parent.parent
NOTES_DIR = ROOT / "data" / "notes"
EXERCISES_DIR = ROOT / "data" / "exercises"
WORDS_CSV = ROOT / "data" / "words.csv"


def parse_note(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        return {"id": path.stem, "title": path.stem, "unit": 0, "body": text}
    parts = text.split("---", 2)
    if len(parts) < 3:
        return {"id": path.stem, "title": path.stem, "unit": 0, "body": text}
    meta_raw, body = parts[1], parts[2]
    meta: dict = {}
    for line in meta_raw.strip().splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip().strip('"')
    meta["body"] = body.strip()
    meta.setdefault("id", path.stem)
    meta.setdefault("title", path.stem)
    meta.setdefault("unit", 0)
    return meta


@st.cache_data
def load_notes() -> list[dict]:
    if not NOTES_DIR.exists():
        return []
    notes = [parse_note(p) for p in sorted(NOTES_DIR.glob("*.md"))]
    notes.sort(key=lambda n: (int(n.get("unit") or 0), n.get("id", "")))
    return notes


@st.cache_data
def load_exercises() -> list[dict]:
    if not EXERCISES_DIR.exists():
        return []
    out = []
    for p in sorted(EXERCISES_DIR.glob("*.json")):
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
            data.setdefault("id", p.stem)
            out.append(data)
        except Exception:
            continue
    return out


@st.cache_data
def load_all_words():
    return load_words(WORDS_CSV)


notes = load_notes()
exercises = load_exercises()
words = load_all_words()

progress = st.session_state.get("progress")
if progress is None:
    try:
        progress = get_store().load_progress(user.user_id)
        st.session_state["progress"] = progress
    except Exception:
        progress = {}

queue = build_queue(
    words, progress, today_ist(), NEW_PER_DAY, REVIEW_CAP, user.hangul_passed
)
due_count = len(queue)

st.title("Today")
st.caption("One note. One review. One exercise. Ten minutes.")

# --- 1. Note -------------------------------------------------------------

st.subheader("1. Read one note")

if notes:
    read = st.session_state.setdefault("notes_read", set())
    unread = [n for n in notes if n["id"] not in read]
    suggested = unread[0] if unread else notes[0]

    st.markdown(f"**Suggested:** Unit {suggested.get('unit', '?')} · {suggested['title']}")

    c1, c2 = st.columns(2)
    with c1:
        if st.button("Open in Book →", use_container_width=True):
            st.session_state["book_note"] = suggested["id"]
            st.switch_page("pages/4_Book.py")
    with c2:
        if st.button("Mark read ✓", use_container_width=True):
            read.add(suggested["id"])
            st.session_state["notes_read"] = read
            st.rerun()

    done_count = sum(1 for n in notes if n["id"] in read)
    st.caption(f"{done_count} / {len(notes)} notes read this session")
else:
    st.info("No notes yet. Add markdown files to data/notes/.")

st.divider()

# --- 2. Review -----------------------------------------------------------

st.subheader("2. Review")

if due_count > 0:
    st.markdown(f"**{due_count}** card(s) due today.")
else:
    st.markdown("Nothing due today. Come back tomorrow.")

if st.button("Start review →", type="primary", use_container_width=True):
    st.switch_page("pages/2_Review.py")

st.divider()

# --- 3. Exercise ---------------------------------------------------------

st.subheader("3. Try one exercise")

if not exercises:
    st.info("No exercises yet. Add JSON files to data/exercises/.")
    st.stop()

ex = exercises[0]
st.markdown(f"**{ex.get('title', 'Exercise')}**")
if ex.get("note_id"):
    st.caption(f"Pairs with note: {ex['note_id']}")

with st.form("exercise_form"):
    answers = []
    for i, q in enumerate(ex.get("questions", [])):
        st.markdown(f"**Q{i + 1}.** {q['prompt']}")
        if q.get("hint"):
            st.caption(f"💡 {q['hint']}")
        ans = st.text_input(f"Answer {i + 1}", key=f"ex_{ex['id']}_{i}")
        answers.append(ans.strip())
    submitted = st.form_submit_button("Check answers")

if submitted:
    questions = ex.get("questions", [])
    correct = 0
    for i, (q, ans) in enumerate(zip(questions, answers)):
        if ans == q["answer"]:
            correct += 1
            st.success(f"Q{i + 1}: ✓ {q['answer']}")
        else:
            st.error(f"Q{i + 1}: ✗ Correct: **{q['answer']}**")
    total = max(len(questions), 1)
    pct = round(100 * correct / total)
    st.markdown(f"**Score: {correct} / {total} ({pct}%)**")