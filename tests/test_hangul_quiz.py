"""Quiz generation and grading rules from blueprint §5.3. Pure."""
from dataclasses import dataclass
from pathlib import Path
from random import Random

import pytest

from core.config import PASS_MARK
from core.hangul_quiz import Question, grade, make_quiz

ROOT = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class FakeItem:
    """Only the attributes make_quiz reads."""
    id: str
    char: str
    type: str
    romanization: str


# 27 quiz-able items — enough for n=20
ITEMS = (
    [FakeItem(f"h{i:02d}", chr(0xAC00 + i), "consonant", f"rom{i:02d}")
     for i in range(1, 21)]
    + [FakeItem(f"v{i:02d}", chr(0xB000 + i), "vowel", f"vrom{i:02d}")
       for i in range(1, 6)]
    + [FakeItem("c01", chr(0xC000), "compound", "crom1")]
    + [FakeItem("d01", chr(0xD000), "double", "drom1")]
    + [FakeItem("b01", "ㄱ ㅋ ㄲ", "batchim", "k")]
)


def _by_id(items=ITEMS):
    return {it.id: it for it in items}


# --- determinism ----------------------------------------------------------

def test_same_seed_same_quiz():
    q1 = make_quiz(ITEMS, Random(42), n=10)
    q2 = make_quiz(ITEMS, Random(42), n=10)
    assert q1 == q2


def test_different_seeds_differ():
    q1 = make_quiz(ITEMS, Random(1), n=10)
    q2 = make_quiz(ITEMS, Random(2), n=10)
    assert q1 != q2


# --- shape ----------------------------------------------------------------

def test_quiz_length():
    assert len(make_quiz(ITEMS, Random(1), n=10)) == 10
    assert len(make_quiz(ITEMS, Random(1), n=20)) == 20


def test_each_question_has_four_distinct_options():
    for seed in range(20):
        for q in make_quiz(ITEMS, Random(seed), n=10):
            assert isinstance(q, Question)
            assert len(q.options) == 4
            assert len(set(q.options)) == 4
            assert q.answer in q.options


def test_answer_matches_kind_and_item():
    lookup = _by_id()
    for seed in range(10):
        for q in make_quiz(ITEMS, Random(seed), n=10):
            item = lookup[q.item_id]
            if q.kind == "char_to_rom":
                assert q.prompt == item.char
                assert q.answer == item.romanization
            elif q.kind == "rom_to_char":
                assert q.prompt == item.romanization
                assert q.answer == item.char
            else:
                pytest.fail(f"unexpected kind {q.kind}")


def test_both_kinds_appear():
    kinds = set()
    for seed in range(10):
        kinds |= {q.kind for q in make_quiz(ITEMS, Random(seed), n=10)}
    assert kinds == {"char_to_rom", "rom_to_char"}


def test_batchim_items_excluded():
    for seed in range(20):
        qs = make_quiz(ITEMS, Random(seed), n=10)
        assert all(q.item_id != "b01" for q in qs)


def test_items_not_mutated():
    before = list(ITEMS)
    make_quiz(ITEMS, Random(3), n=10)
    assert list(ITEMS) == before


# --- limits ---------------------------------------------------------------

def test_n_too_large_raises():
    with pytest.raises(ValueError, match="quiz items"):
        make_quiz(ITEMS[:5], Random(1), n=10)


def test_generator_input_is_safe():
    qs = make_quiz((it for it in ITEMS), Random(4), n=10)
    assert len(qs) == 10


# --- grading --------------------------------------------------------------

def test_grade_all_correct():
    qs = make_quiz(ITEMS, Random(7), n=10)
    assert grade(qs, [q.answer for q in qs]) == 1.0


def test_grade_half_correct():
    qs = make_quiz(ITEMS, Random(7), n=10)
    answers = [q.answer if i < 5 else "wrong" for i, q in enumerate(qs)]
    assert grade(qs, answers) == 0.5


def test_grade_none_correct():
    qs = make_quiz(ITEMS, Random(7), n=10)
    assert grade(qs, ["nope"] * 10) == 0.0


def test_grade_empty_quiz():
    assert grade([], []) == 0.0


def test_grade_short_answers_count_as_wrong():
    qs = make_quiz(ITEMS, Random(7), n=10)
    answers = [q.answer for q in qs[:6]]
    assert grade(qs, answers) == pytest.approx(0.6)


def test_pass_mark_boundary():
    qs = make_quiz(ITEMS, Random(11), n=20)
    right = [q.answer for q in qs]

    assert grade(qs, right) == 1.0

    eighteen = right[:18] + ["wrong", "wrong"]
    assert grade(qs, eighteen) == 0.9
    assert grade(qs, eighteen) >= PASS_MARK

    seventeen = right[:17] + ["wrong"] * 3
    assert grade(qs, seventeen) < PASS_MARK


# --- real CSV integration -------------------------------------------------

def test_real_hangul_csv_quiz():
    from core.content import load_hangul
    items = load_hangul(ROOT / "data" / "hangul.csv")
    qs = make_quiz(items, Random(5), n=20)
    assert len(qs) == 20
    for q in qs:
        assert len(q.options) == 4
        assert len(set(q.options)) == 4
        assert q.answer in q.options