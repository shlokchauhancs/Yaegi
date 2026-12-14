"""Temporary Day 0 smoke test: prove the app can read one Sheet cell."""
import streamlit as st
import gspread

st.set_page_config(page_title="Yaegi", layout="centered")
st.title("Yaegi — setup check")

creds = dict(st.secrets["gcp_service_account"])
client = gspread.service_account_from_dict(creds)
sheet = client.open_by_key(st.secrets["sheet_id"])
users = sheet.worksheet("users")

value = users.acell("A1").value
st.success(f"Connected. users!A1 = {value!r}")

if value != "user_id":
    st.warning("Expected the header 'user_id' in users!A1. Check the headers in Block C.")