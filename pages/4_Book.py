"""The Book — grammar notes in Hindi (the wedge, made visible)."""
from __future__ import annotations

from pathlib import Path

import streamlit as st

from core.ui import inject_theme

if "user" not in st.session_state:
    st.switch_page("app.py")
    st.stop()

st.set_page_config(page_title="Yaegi — Book", layout="centered")
inject_theme()

NOTES_DIR = Path(__file__).resolve().parent.parent / "data" / "notes"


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


notes = load_notes()

st.title("The Book")
st.caption("Grammar notes in Hindi. One pattern per note. Read a note, then drill the words.")

if not notes:
    st.info("No notes yet. Add markdown files to data/notes/.")
    st.stop()

options = {f"Unit {n.get('unit', '?')} · {n['title']}": n["id"] for n in notes}
current_id = st.session_state.get("book_note") or notes[0]["id"]
default_index = (
    list(options.values()).index(current_id) if current_id in options.values() else 0
)

picked_label = st.selectbox("Note", list(options.keys()), index=default_index)
picked_id = options[picked_label]
st.session_state["book_note"] = picked_id

note = next(n for n in notes if n["id"] == picked_id)
verified = str(note.get("verified", "false")).lower() == "true"

if not verified:
    st.warning(
        "⚠ Unverified — this note hasn't been checked against a dictionary or teacher yet."
    )

st.markdown(note["body"])

st.divider()
if st.button("Review the words for this note →", type="primary"):
    st.switch_page("pages/2_Review.py")