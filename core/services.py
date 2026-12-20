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