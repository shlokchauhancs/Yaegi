"""Constants shared across the app. No I/O, no Streamlit imports."""
from datetime import date, datetime, timezone, timedelta

NEW_PER_DAY = 10
REVIEW_CAP = 100
PASS_MARK = 0.9
TZ = "Asia/Kolkata"

IST = timezone(timedelta(hours=5, minutes=30))


def today_ist() -> date:
    """Today's date in Asia/Kolkata, regardless of where the server runs."""
    return datetime.now(IST).date()