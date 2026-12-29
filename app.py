"""Yaegi — entry point: login screen."""
import streamlit as st

from core.auth import AuthError, login
from core.services import get_store
from core.ui import inject_theme

st.set_page_config(page_title="Yaegi", layout="centered")
inject_theme()

if "user" not in st.session_state:
    st.markdown(
        """
        <div class="hero">
          <div class="hero-title">Yaegi</div>
          <div class="hero-sub">Korean, from Hindi · 여기 means "here"</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.caption(
        "Nickname + 4-digit PIN. First visit creates the account. "
        "Use a throwaway nickname and a PIN you use nowhere else."
    )

    with st.form("login"):
        nick = st.text_input("Nickname", max_chars=20)
        pin = st.text_input("4-digit PIN", type="password", max_chars=4)
        submitted = st.form_submit_button("Continue")

    if submitted:
        try:
            user = login(nick, pin, get_store(), st.secrets["pin_salt"])
        except AuthError as e:
            st.error(str(e))
        else:
            st.session_state["user"] = user
            st.switch_page("pages/0_Today.py")
    st.stop()

user = st.session_state["user"]
st.title("Yaegi")
st.success(f"Signed in as {user.user_id}")
if st.button("Continue to Today →"):
    st.switch_page("pages/0_Today.py")
if st.button("Sign out"):
    del st.session_state["user"]
    st.rerun()
    