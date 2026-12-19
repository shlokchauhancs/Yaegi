"""Hangul quiz: question generation and grading.

Pure: no I/O, no Streamlit imports. Takes an explicit random generator so
tests are repeatable (blueprint §7).
"""
from __future__ import annotations

from dataclasses import dataclass
from random import Random
from typing import Iterable, Sequence

QUIZ_TYPES = {"consonant", "double", "vowel", "compound"}
KINDS = ("char_to_rom", "rom_to_char")
OPTION_COUNT = 4


@dataclass(frozen=True)
class Question:
    item_id: str
    kind: str                    # "char_to_rom" | "rom_to_char"
    prompt: str
    options: tuple[str, ...]     # 4 distinct, shuffled
    answer: str


def _quiz_items(items: Iterable) -> list:
    """Single-character items only — batchim rows are multi-char."""
    return [it for it in items if getattr(it, "type", None) in QUIZ_TYPES]


def _value(item, kind: str) -> str:
    return item.romanization if kind == "char_to_rom" else item.char


def make_quiz(items: Iterable, rng: Random, n: int = 20) -> list[Question]:
    pool = _quiz_items(items)
    if n > len(pool):
        raise ValueError(f"need {n} quiz items, only {len(pool)} available")

    chosen = rng.sample(pool, n)
    out: list[Question] = []

    for item in chosen:
        kind = rng.choice(KINDS)
        answer = _value(item, kind)
        prompt = item.char if kind == "char_to_rom" else item.romanization

        candidates = [_value(o, kind) for o in pool if o.id != item.id]
        rng.shuffle(candidates)

        seen = {answer}
        distractors: list[str] = []
        for c in candidates:
            if c in seen:
                continue
            seen.add(c)
            distractors.append(c)
            if len(distractors) == OPTION_COUNT - 1:
                break

        if len(distractors) < OPTION_COUNT - 1:
            raise ValueError(f"not enough distinct options for item {item.id}")

        options = [answer, *distractors]
        rng.shuffle(options)
        out.append(Question(item.id, kind, prompt, tuple(options), answer))

    return out


def grade(quiz: Sequence[Question], answers: Sequence[str]) -> float:
    """Fraction correct (0.0–1.0). Missing answers count as wrong."""
    if not quiz:
        return 0.0
    correct = sum(1 for q, a in zip(quiz, answers) if a == q.answer)
    return correct / len(quiz)