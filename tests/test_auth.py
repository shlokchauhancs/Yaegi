"""Auth rules: nickname/PIN validation, salted hashing, first-visit creation."""
import hashlib

import pytest

from core.auth import (
    AuthError,
    User,
    hash_pin,
    login,
    normalize_nickname,
    validate_pin,
)

SALT = "unit-test-salt"


class FakeStore:
    """Same users-surface as core.store.Store, in memory."""

    def __init__(self):
        self.users: dict[str, User] = {}
        self.calls: list[tuple[str, str]] = []

    def get_user(self, user_id: str):
        self.calls.append(("get_user", user_id))
        return self.users.get(user_id)

    def create_user(self, user_id: str, pin_hash: str) -> User:
        self.calls.append(("create_user", user_id))
        u = User(
            user_id=user_id,
            pin_hash=pin_hash,
            created_at="2026-12-18T12:00:00+05:30",
            hangul_passed=False,
            new_per_day=10,
        )
        self.users[user_id] = u
        return u


# --- nickname -------------------------------------------------------------

def test_nickname_lowercased_and_stripped():
    assert normalize_nickname("  Shlok  ") == "shlok"


@pytest.mark.parametrize("bad", ["", "ab", "a" * 21, "has space", "no!punct", "रामराम"])
def test_bad_nicknames_raise(bad):
    with pytest.raises(AuthError):
        normalize_nickname(bad)


@pytest.mark.parametrize("good", ["abc", "shlok_123", "a-b-c", "a" * 20])
def test_good_nicknames_pass(good):
    assert normalize_nickname(good) == good


# --- pin ------------------------------------------------------------------

@pytest.mark.parametrize("good", ["0000", "1234", "9999"])
def test_good_pins_pass(good):
    assert validate_pin(good) == good


@pytest.mark.parametrize("bad", ["", "123", "12345", "12a4", "abcd", "12 4"])
def test_bad_pins_raise(bad):
    with pytest.raises(AuthError):
        validate_pin(bad)


# --- hashing --------------------------------------------------------------

def test_hash_pin_matches_salted_sha256():
    assert hash_pin("1234", SALT) == hashlib.sha256((SALT + "1234").encode()).hexdigest()


def test_hash_pin_depends_on_salt():
    assert hash_pin("1234", "salt-a") != hash_pin("1234", "salt-b")


def test_hash_pin_is_not_the_pin():
    h = hash_pin("1234", SALT)
    assert "1234" not in h
    assert len(h) == 64


# --- login ----------------------------------------------------------------

def test_first_login_creates_user():
    store = FakeStore()
    user = login("  Shlok ", "1234", store, SALT)
    assert user.user_id == "shlok"
    assert user.pin_hash == hash_pin("1234", SALT)
    assert user.hangul_passed is False
    assert user.new_per_day == 10
    assert store.calls == [("get_user", "shlok"), ("create_user", "shlok")]


def test_returning_user_with_right_pin():
    store = FakeStore()
    first = login("shlok", "1234", store, SALT)
    store.calls.clear()
    again = login("SHLOK", "1234", store, SALT)
    assert again == first
    assert store.calls == [("get_user", "shlok")]     # no create on returning login


def test_wrong_pin_raises_generic_error():
    store = FakeStore()
    login("shlok", "1234", store, SALT)
    store.calls.clear()
    with pytest.raises(AuthError) as exc:
        login("shlok", "9999", store, SALT)
    msg = str(exc.value).lower()
    assert "pin" in msg
    assert "different" in msg or "another" in msg
    assert store.calls == [("get_user", "shlok")]     # nothing written
    assert store.users["shlok"].pin_hash == hash_pin("1234", SALT)


def test_bad_inputs_do_not_touch_the_store():
    store = FakeStore()
    with pytest.raises(AuthError):
        login("ab", "1234", store, SALT)
    with pytest.raises(AuthError):
        login("shlok", "12", store, SALT)
    assert store.calls == []