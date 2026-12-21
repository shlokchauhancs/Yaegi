"""Streamlit-facing helpers shared by pages: a cached Google Store.

This is the only module that mixes Streamlit and store.py — store.py itself
stays Streamlit-free.
"""
from __future__ import annotations

import streamlit as st

from core.store import Store


@st.cache_resource
def get_store() -> Store:
    """One Store per server process — reuses the Google client across reruns."""
    return Store(
        st.secrets["sheet_id"],
        dict(st.secrets["gcp_service_account"]),
    )
def flush_progress() -> bool:
    """Flush dirty progress + log to the Sheet. True on success.

    On failure: sets st.session_state["save_error"], returns False, and the
    caller keeps the dirty data for a retry. Never raises.
    """
    dirty = st.session_state.get("dirty") or {}
    log_rows = st.session_state.get("log_buffer") or []
    if not dirty and not log_rows:
        return True

    user = st.session_state.get("user")
    if not user:
        return False

    try:
        store = get_store()
        if dirty:
            store.save_progress(user.user_id, dirty)
        if log_rows:
            store.append_log(log_rows)
        st.session_state["dirty"] = {}
        st.session_state["log_buffer"] = []
        st.session_state["reviews_since_flush"] = 0
        st.session_state.pop("save_error", None)
        return True
    except Exception as e:  # noqa: BLE001
        st.session_state["save_error"] = str(e)
        return False