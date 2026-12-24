"""Visual theme — CSS-only, no JS. Call inject_theme() once per page."""
from __future__ import annotations

import streamlit as st

_THEME_CSS = """
<style>
/* ============ Global ============ */
.stApp {
    background:
        radial-gradient(circle at 15% 20%, rgba(99, 102, 241, 0.16) 0%, transparent 45%),
        radial-gradient(circle at 85% 80%, rgba(236, 72, 153, 0.14) 0%, transparent 45%),
        radial-gradient(circle at 50% 50%, rgba(20, 184, 166, 0.08) 0%, transparent 60%),
        #0a0a12;
    color: #e6e6f0;
}

#MainMenu, footer { visibility: hidden; }
header { background: transparent !important; }

.block-container { max-width: 760px; padding-top: 2rem; padding-bottom: 4rem; }

h1, h2, h3 {
    color: #ffffff !important;
    letter-spacing: -0.02em;
    font-weight: 700 !important;
}

/* ============ Buttons ============ */
.stButton > button {
    background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
    color: #fff !important;
    border: none;
    border-radius: 12px;
    padding: 0.6rem 1.4rem;
    font-weight: 600;
    transition: transform 0.15s ease, box-shadow 0.15s ease;
    box-shadow: 0 4px 16px rgba(99, 102, 241, 0.35);
}
.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 28px rgba(99, 102, 241, 0.55);
}
.stButton > button:active { transform: translateY(0); }

/* ============ 3D flip card (Review) ============ */
.flip-card {
    perspective: 1400px;
    width: 100%;
    height: clamp(260px, 45vh, 340px);
    margin: 1.5rem 0 1rem 0;
}
.flip-card-inner {
    position: relative;
    width: 100%;
    height: 100%;
    transform-style: preserve-3d;
    transform: rotateY(0deg);
}
.flip-card-inner.flipped {
    animation: flipToBack 0.7s cubic-bezier(0.4, 0.0, 0.2, 1) both;
}
@keyframes flipToBack {
    from { transform: rotateY(0deg); }
    to   { transform: rotateY(180deg); }
}
.flip-card-face {
    position: absolute;
    inset: 0;
    backface-visibility: hidden;
    -webkit-backface-visibility: hidden;
    border-radius: 24px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 2rem;
    text-align: center;
    background:
        linear-gradient(135deg, rgba(99, 102, 241, 0.22) 0%, rgba(139, 92, 246, 0.10) 100%),
        rgba(20, 20, 35, 0.85);
    border: 1px solid rgba(255, 255, 255, 0.12);
    box-shadow:
        0 20px 60px rgba(0, 0, 0, 0.6),
        inset 0 1px 0 rgba(255, 255, 255, 0.08);
}
.flip-card-back { transform: rotateY(180deg); }

.hangul-big {
    font-size: 72px;
    font-weight: 700;
    color: #ffffff;
    letter-spacing: -0.02em;
    text-shadow: 0 4px 24px rgba(139, 92, 246, 0.5);
}
.flip-label {
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 0.15em;
    color: rgba(255, 255, 255, 0.4);
    margin-bottom: 0.8rem;
}
.flip-answer-rom { font-size: 22px; color: #a5b4fc; font-weight: 500; margin-bottom: 0.3rem; }
.flip-answer-eng { font-size: 18px; color: #e6e6f0; margin-bottom: 0.9rem; }
.flip-answer-hindi { font-size: 24px; color: #fbbf24; font-weight: 600; }
.flip-warn { margin-top: 0.8rem; font-size: 12px; color: #fbbf24; }

/* ============ Login hero ============ */
.hero { text-align: center; padding: 2rem 0 1rem; }
.hero-title {
    font-size: 56px;
    font-weight: 800;
    letter-spacing: -0.03em;
    background: linear-gradient(135deg, #a5b4fc 0%, #fbbf24 60%, #f472b6 100%);
    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 0.4rem;
    line-height: 1.05;
}
.hero-sub { color: rgba(255, 255, 255, 0.55); font-size: 15px; }

/* ============ Metric tiles ============ */
.metric-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
    gap: 12px;
    margin: 1.5rem 0;
}
.metric-tile {
    background: rgba(255, 255, 255, 0.04);
    border: 1px solid rgba(255, 255, 255, 0.10);
    border-radius: 16px;
    padding: 1rem 1.2rem;
    text-align: center;
}
.metric-value { font-size: 34px; font-weight: 700; color: #fff; line-height: 1.1; }
.metric-label {
    font-size: 12px;
    color: rgba(255, 255, 255, 0.5);
    text-transform: uppercase;
    letter-spacing: 0.1em;
    margin-top: 0.4rem;
}

/* ============ Inputs ============ */
.stTextInput > div > div > input {
    background: rgba(255, 255, 255, 0.05) !important;
    border: 1px solid rgba(255, 255, 255, 0.10) !important;
    border-radius: 12px !important;
    color: #ffffff !important;
    padding: 0.7rem 1rem !important;
}
.stTextInput > div > div > input:focus {
    border-color: #8b5cf6 !important;
    box-shadow: 0 0 0 3px rgba(139, 92, 246, 0.25) !important;
}

/* ============ Sidebar ============ */
section[data-testid="stSidebar"] {
    background: rgba(10, 10, 20, 0.85);
    backdrop-filter: blur(20px);
    border-right: 1px solid rgba(255, 255, 255, 0.06);
}

/* ============ Radio (quiz options) ============ */
div[role="radiogroup"] > label {
    background: rgba(255, 255, 255, 0.04) !important;
    border: 1px solid rgba(255, 255, 255, 0.08) !important;
    border-radius: 12px !important;
    padding: 0.7rem 1rem !important;
    margin-bottom: 0.4rem !important;
    transition: all 0.15s ease !important;
    cursor: pointer;
}
div[role="radiogroup"] > label:hover {
    background: rgba(99, 102, 241, 0.15) !important;
    border-color: rgba(99, 102, 241, 0.5) !important;
}

/* ============ Alerts ============ */
.stSuccess {
    background: rgba(20, 184, 166, 0.15) !important;
    border: 1px solid rgba(20, 184, 166, 0.35) !important;
    color: #99f6e4 !important;
    border-radius: 14px !important;
}
.stWarning {
    background: rgba(251, 191, 36, 0.12) !important;
    border: 1px solid rgba(251, 191, 36, 0.30) !important;
    color: #fde68a !important;
    border-radius: 14px !important;
}
.stError {
    background: rgba(244, 63, 94, 0.12) !important;
    border: 1px solid rgba(244, 63, 94, 0.30) !important;
    color: #fecdd3 !important;
    border-radius: 14px !important;
}

/* ============ Mobile ============ */
@media (max-width: 480px) {
    .hangul-big { font-size: 52px; }
    .hero-title { font-size: 40px; }
    .flip-card { height: clamp(220px, 40vh, 280px); }
    .block-container { padding-top: 1rem; }
}
</style>
"""


def inject_theme() -> None:
    """Inject the global theme CSS. Call once per page, after set_page_config."""
    st.markdown(_THEME_CSS, unsafe_allow_html=True)