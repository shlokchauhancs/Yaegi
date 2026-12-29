"""Load and Validate the static CSV content .
Pure: nostreamlit imports , no network . Raises ValueError on bad data so the app fails early at startup rather than teaching wrong things."""
from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
import pandas as pd

WORD_COLUMNS=[
    "id", "korean", "romanization", "english", "hindi",
    "pos", "unit", "unit_name", "source",
    "example", "example_source", "verified",
]
HANGUL_COLUMNS=[
    "id", "char", "type", "romanization", "hindi_anchor", "note", "verified",
]
POS_CODES= {"n", "v", "adj", "num", "pron", "adv", "qw", "expr"}
HANGUL_TYPES= {"consonant", "double", "vowel", "compound", "batchim"}
UNITS=range(1,11)

@dataclass(frozen=True)
class word:
    id:str
    korean:str
    romanization: str
    english: str
    hindi:str
    pos:str
    unit:int
    unit_name:str
    source:str
    example:str
    example_source: str
    verified:bool
@dataclass(frozen=True)
class HangulItem:
    id: str
    char: str
    type: str
    romanization: str
    hindi_anchor: str
    note: str
    verified: bool

#--helpers------------------------

def _read(path,columns,kind):
    p=Path(path)
    if not p.exists():
        raise FileNotFoundError(f"{kind} file not found:{p}")
    df = pd.read_csv(p, encoding="utf-8-sig", dtype=str, keep_default_na=False)
    missing = [c for c in columns if c not in df.columns]
    if missing:
        raise ValueError(f"{kind}: missing column(s) {missing} in {p.name}")
    return df

def _check_non_empty(df, columns, kind):
    for col in columns:
        bad = df[df[col].str.strip() == ""]
        if len(bad):
            raise ValueError(f"{kind}: empty {col!r} in id(s) {list(bad['id'])}")


def _parse_bool(series, kind):
    vals = series.str.strip().str.lower()
    bad = vals[~vals.isin({"true", "false"})]
    if len(bad):
        raise ValueError(f"{kind}: 'verified' must be true or false, got {list(bad)}")
    return vals == "true"


def _check_verified_source(rows, verified, kind):
    for r, v in zip(rows, verified):
        if not v:
            continue
        src = r["source"].strip()
        if not src:
            raise ValueError(f"{kind}: verified row {r['id']} has no source")
        if "claude" in src.lower():
            raise ValueError(
                f"{kind}: verified row {r['id']} cites a Claude draft — "
                "check with a real source first"
            )


# -- public loaders --------------------------------------------------------

def load_words(path="data/words.csv") -> list[word]:
    df = _read(path, WORD_COLUMNS, "words")
    _check_non_empty(
        df, ["id", "korean", "romanization", "english", "hindi", "pos"], "words"
    )

    if df["id"].duplicated().any():
        dup = sorted(set(df.loc[df["id"].duplicated(keep=False), "id"]))
        raise ValueError(f"words: duplicate id(s) {dup}")

    dup_pair = df.duplicated(subset=["korean", "pos"], keep=False)
    if dup_pair.any():
        pairs = df.loc[dup_pair, ["korean", "pos"]].drop_duplicates().to_dict("records")
        raise ValueError(f"words: duplicate (korean, pos) pair(s): {pairs}")

    unit = pd.to_numeric(df["unit"], errors="coerce")
    bad_unit = df[unit.isna() | ~unit.isin(list(UNITS))]
    if len(bad_unit):
        raise ValueError(f"words: unit must be 1-10, got {list(bad_unit['id'])}")

    bad_pos = df[~df["pos"].isin(POS_CODES)]
    if len(bad_pos):
        raise ValueError(f"words: unknown pos code(s) {list(bad_pos['pos'])}")

    verified = _parse_bool(df["verified"], "words")
    rows = df.to_dict("records")
    _check_verified_source(rows, verified, "words")

    return [
        word(
            id=r["id"].strip(),
            korean=r["korean"].strip(),
            romanization=r["romanization"].strip(),
            english=r["english"].strip(),
            hindi=r["hindi"].strip(),
            pos=r["pos"].strip(),
            unit=int(u),
            unit_name=r["unit_name"].strip(),
            source=r["source"].strip(),
            example=r["example"].strip(),
            example_source=r["example_source"].strip(),
            verified=bool(v),
        )
        for r, u, v in zip(rows, unit, verified)
    ]


def load_hangul(path="data/hangul.csv") -> list[HangulItem]:
    df = _read(path, HANGUL_COLUMNS, "hangul")
    _check_non_empty(df, ["id", "char", "type", "romanization"], "hangul")

    if df["id"].duplicated().any():
        dup = sorted(set(df.loc[df["id"].duplicated(keep=False), "id"]))
        raise ValueError(f"hangul: duplicate id(s) {dup}")

    bad_type = df[~df["type"].isin(HANGUL_TYPES)]
    if len(bad_type):
        raise ValueError(f"hangul: unknown type(s) {list(bad_type['type'])}")

    verified = _parse_bool(df["verified"], "hangul")
    rows = df.to_dict("records")

    return [
        HangulItem(
            id=r["id"].strip(),
            char=r["char"].strip(),
            type=r["type"].strip(),
            romanization=r["romanization"].strip(),
            hindi_anchor=r["hindi_anchor"].strip(),
            note=r["note"].strip(),
            verified=bool(v),
        )
        for r, v in zip(rows, verified)
    ]