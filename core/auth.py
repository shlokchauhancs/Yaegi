"""Nickname + PIN login. No plaintext PINs ever."""
from __future__ import annotations
import hashlib
import re
from dataclasses import dataclass
from datetime import datetime
from core.config import IST 
NICK_RE = re.compile(r"^[a-z0-9_-]{3,20}$")
PIN_RE = re.compile(r"^\d{4}$")


class AuthError(Exception):
    """Login cannot proceed. The message is safe to show the learner."""


@dataclass(frozen=True)
class User:
    user_id: str
    pin_hash: str
    created_at: str
    hangul_passed: bool
    new_per_day: int


def now_ist_iso() -> str:
    """Timestamp string in Asia/Kolkata, per blueprint §8.2."""
    return datetime.now(IST).isoformat(timespec="seconds")


def normalize_nickname(nick: str) -> str:
    n = (nick or "").strip().lower()
    if not NICK_RE.match(n):
        raise AuthError(
            "Nickname must be 3-20 characters: letters, digits, underscore or hyphen."
        )
    return n


def validate_pin(pin: str) -> str:
    p = (pin or "").strip()
    if not PIN_RE.match(p):
        raise AuthError("PIN must be exactly 4 digits.")
    return p


def hash_pin(pin: str, salt: str) -> str:
    """Salted SHA-256. Deliberately weak — the v1 PIN only stops friends
    mixing up each other's progress (blueprint §5.4)."""
    return hashlib.sha256((salt + pin).encode("utf-8")).hexdigest()


def login(nick: str, pin: str, store, salt: str) -> User:
    """Return the user, creating it on first visit.

    - new nickname               -> create the user row (first visit)
    - known nickname + right PIN -> return the user
    - known nickname + wrong PIN -> AuthError, generic message (blueprint §12)
    """
    user_id = normalize_nickname(nick)
    pin = validate_pin(pin)
    pin_hash = hash_pin(pin, salt)

    user = store.get_user(user_id)
    if user is None:
        return store.create_user(user_id, pin_hash)

    if user.pin_hash != pin_hash:
        raise AuthError(
            "Wrong PIN for that nickname. "
            "If the nickname isn't yours, pick a different one."
        )
    return user