"""Validation rules from blueprint §8.3 , enforced on both CSV files."""
from pathlib import Path
import pandas as pd
import pytest

from core.content import(
    HANGUL_COLUMNS,
    WORD_COLUMNS,
    load_hangul,
    load_words,
)
ROOT= Path(__file__).resolve().parent.parent
WORDS_CSV=ROOT/"data"/"words.csv"
HANGUL_CSV=ROOT/"data"/"hangul.csv"

def _word(**over):
    base= dict(
        id="w001", korean="물", romanization="mul", english="water", hindi="पानी",
        pos="n", unit="1", unit_name="Greetings and expressions", source="",
        example="", example_source="", verified="false",
    )
    base.update(over)
    return base

def _write(tmp_path, rows, columns=WORD_COLUMNS, name="words.csv"):
    p = tmp_path / name
    pd.DataFrame(rows, columns=columns).to_csv(p, index=False, encoding="utf-8-sig")
    return p


# --- the real files -------------------------------------------------------

def test_real_words_load():
    words = load_words(WORDS_CSV)
    assert len(words) >= 12
    assert {w.unit for w in words} == {1, 2, 3, 4, 5, 6, 7, 8, 9, 10}
    assert all(isinstance(w.unit, int) for w in words)
    assert all(w.verified is False for w in words)


def test_real_hangul_load():
    items = load_hangul(HANGUL_CSV)
    assert len(items) == 47
    assert {i.type for i in items} == {
        "consonant", "double", "vowel", "compound", "batchim"
    }
    assert all(i.verified is False for i in items)


# --- validation -----------------------------------------------------------

def test_missing_column_raises(tmp_path):
    p = _write(tmp_path, [_word()], columns=WORD_COLUMNS[:-1])
    with pytest.raises(ValueError, match="missing column"):
        load_words(p)


def test_duplicate_id_raises(tmp_path):
    p = _write(tmp_path, [
        _word(id="w001"),
        _word(id="w001", korean="밥", pos="n"),
    ])
    with pytest.raises(ValueError, match="duplicate id"):
        load_words(p)


def test_duplicate_korean_pos_raises(tmp_path):
    p = _write(tmp_path, [
        _word(korean="물", pos="n"),
        _word(id="w002", korean="물", pos="n"),
    ])
    with pytest.raises(ValueError, match=r"duplicate \(korean, pos\)"):
        load_words(p)


def test_empty_hindi_raises(tmp_path):
    p = _write(tmp_path, [_word(hindi="")])
    with pytest.raises(ValueError, match="empty 'hindi'"):
        load_words(p)


def test_unit_out_of_range_raises(tmp_path):
    p = _write(tmp_path, [_word(unit="11")])
    with pytest.raises(ValueError, match="unit must be 1-10"):
        load_words(p)


def test_unknown_pos_raises(tmp_path):
    p = _write(tmp_path, [_word(pos="zzz")])
    with pytest.raises(ValueError, match="unknown pos"):
        load_words(p)


def test_verified_requires_source(tmp_path):
    p = _write(tmp_path, [_word(verified="true", source="")])
    with pytest.raises(ValueError, match="has no source"):
        load_words(p)


def test_verified_rejects_claude_draft(tmp_path):
    p = _write(tmp_path, [_word(verified="true", source="Claude draft 2026-12-06")])
    with pytest.raises(ValueError, match="Claude draft"):
        load_words(p)


def test_verified_true_with_real_source_ok(tmp_path):
    p = _write(tmp_path, [
        _word(verified="true", source="Korean teacher, checked 2027-01-05")
    ])
    words = load_words(p)
    assert words[0].verified is True


def test_bom_is_handled(tmp_path):
    # written with utf-8-sig above; if BOM broke the header, id would be '\ufeffid'
    p = _write(tmp_path, [_word()])
    words = load_words(p)
    assert words[0].id == "w001"


def test_hangul_unknown_type_raises(tmp_path):
    rows = [dict(
        id="h01", char="ㄱ", type="banana", romanization="g/k",
        hindi_anchor="क/ग", note="", verified="false",
    )]
    p = _write(tmp_path, rows, columns=HANGUL_COLUMNS, name="hangul.csv")
    with pytest.raises(ValueError, match="unknown type"):
        load_hangul(p)
