"""All Google Sheets reads and writes. The only file that talks to Google."""
from __future__ import annotations

import gspread

from core.auth import User, now_ist_iso
from core.config import NEW_PER_DAY


def _as_bool(v) -> bool:
    return str(v).strip().upper() in ("TRUE", "1", "YES")


def _as_int(v, default: int) -> int:
    try:
        return int(float(str(v).strip()))
    except (TypeError, ValueError):
        return default


def _row_to_user(r: dict) -> User:
    return User(
        user_id=str(r.get("user_id", "")).strip(),
        pin_hash=str(r.get("pin_hash", "")).strip(),
        created_at=str(r.get("created_at", "")).strip(),
        hangul_passed=_as_bool(r.get("hangul_passed", "")),
        new_per_day=_as_int(r.get("new_per_day", ""), NEW_PER_DAY),
    )


class Store:
    """Google Sheet tabs: users, progress, log (blueprint §8.2)."""

    def __init__(self, sheet_id: str, creds: dict):
        client = gspread.service_account_from_dict(creds)
        book = client.open_by_key(sheet_id)
        self._users = book.worksheet("users")
        self._progress = book.worksheet("progress")
        self._log = book.worksheet("log")

    # -- users ----------------------------------------------------------

    def get_user(self, user_id: str) -> User | None:
        for r in self._users.get_all_records():
            if str(r.get("user_id", "")).strip() == user_id:
                return _row_to_user(r)
        return None

    def create_user(self, user_id: str, pin_hash: str) -> User:
        created_at = now_ist_iso()
        self._users.append_row([user_id, pin_hash, created_at, "FALSE", NEW_PER_DAY])
        return User(
            user_id=user_id,
            pin_hash=pin_hash,
            created_at=created_at,
            hangul_passed=False,
            new_per_day=NEW_PER_DAY,
        )

    def update_user(self, user_id: str, **fields) -> None:
        """Update named columns for one user."""
        rows = self._users.get_all_values()
        if not rows:
            raise KeyError(f"user not found: {user_id}")
        headers = [h.strip() for h in rows[0]]
        for name in fields:
            if name not in headers:
                raise KeyError(f"unknown users column: {name}")
        for i, row in enumerate(rows[1:], start=2):
            if row and row[0].strip() == user_id:
                for name, value in fields.items():
                    self._users.update_cell(i, headers.index(name) + 1, value)
                return
        raise KeyError(f"user not found: {user_id}")

    # -- progress -------------------------------------------------------

    def load_progress(self, user_id: str) -> dict:
        """All progress rows for one user -> {card_id: CardState}."""
        from datetime import date
        from core.srs import CardState

        out: dict[str, CardState] = {}
        for r in self._progress.get_all_records():
            if str(r.get("user_id", "")).strip() != user_id:
                continue
            card_id = str(r.get("card_id", "")).strip()
            if not card_id:
                continue
            try:
                out[card_id] = CardState(
                    reps=int(r["reps"]),
                    interval=int(r["interval"]),
                    ease=float(r["ease"]),
                    due=date.fromisoformat(str(r["due"]).strip()[:10]),
                )
            except (ValueError, KeyError, TypeError):
                continue
        return out

    def save_progress(self, user_id: str, states: dict) -> None:
        """Batch write: update existing in ONE call, append new in ONE call."""
        if not states:
            return

        all_rows = self._progress.get_all_values()
        existing: dict[str, int] = {}
        for i, row in enumerate(all_rows[1:], start=2):
            if row and row[0].strip() == user_id:
                existing[row[1].strip()] = i

        now = now_ist_iso()
        updates = []
        new_rows = []

        for card_id, state in states.items():
            if card_id in existing:
                row_num = existing[card_id]
                updates.append({
                    "range": f"C{row_num}:G{row_num}",
                    "values": [[
                        str(state.reps),
                        str(state.interval),
                        str(state.ease),
                        state.due.isoformat(),
                        now,
                    ]],
                })
            else:
                new_rows.append([
                    user_id,
                    card_id,
                    str(state.reps),
                    str(state.interval),
                    str(state.ease),
                    state.due.isoformat(),
                    now,
                ])

        if updates:
            self._progress.batch_update(updates)
        if new_rows:
            self._progress.append_rows(new_rows)

    def append_log(self, rows: list) -> None:
        """Append log entries: [user_id, card_id, rating, timestamp]."""
        if not rows:
            return
        self._log.append_rows(rows)

    def load_log(self, user_id: str) -> list[dict]:
        """All log entries for one user -> [{card_id, rating, timestamp}, ...]."""
        out: list[dict] = []
        for r in self._log.get_all_records():
            if str(r.get("user_id", "")).strip() != user_id:
                continue
            out.append({
                "card_id": str(r.get("card_id", "")).strip(),
                "rating": str(r.get("rating", "")).strip(),
                "timestamp": str(r.get("timestamp", "")).strip(),
            })
        return out