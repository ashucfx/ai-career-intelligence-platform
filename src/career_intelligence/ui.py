"""Shared visual style and page components for the Streamlit application."""
import streamlit as st


def apply_theme() -> None:
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
    :root { --ink:#17263c; --muted:#65758b; --line:#e5eaf2; --blue:#315efb; --mint:#16a085; --canvas:#f6f8fc; }
    html, body, [class*="css"] { font-family:'DM Sans',sans-serif; color:var(--ink); }
    h1,h2,h3 { font-family:'Manrope',sans-serif; letter-spacing:-.035em; color:var(--ink); }
    h1 { font-size:2.35rem !important; font-weight:800 !important; }
    .block-container { padding-top:2rem; max-width:1320px; }
    .hero { position:relative; overflow:hidden; padding:2rem 2.2rem; border:1px solid #e5eaf2; border-radius:22px; background:linear-gradient(120deg,#f7f9ff 0%,#f2f8ff 55%,#f1fbf8 100%); margin:0 0 1.35rem; }
    .hero:after { content:''; position:absolute; width:230px; height:230px; right:-60px; top:-100px; border:38px solid rgba(49,94,251,.06); border-radius:50%; }
    .hero p,.subtle { color:var(--muted); font-size:1.02rem; max-width:760px; margin-bottom:0; }
    .eyebrow { color:var(--blue); text-transform:uppercase; letter-spacing:.13em; font-size:.72rem; font-weight:800; margin-bottom:.55rem; }
    .eyebrow span { color:#7f8da2; }
    .panel { border:1px solid var(--line); border-radius:17px; padding:1.2rem 1.3rem; background:white; box-shadow:0 4px 16px rgba(24,45,80,.035); min-height:138px; }
    .panel p { color:var(--muted); margin:0; }
    .panel h3 { font-size:1.04rem; margin:.45rem 0; }
    .step { color:var(--blue); font-size:.74rem; font-weight:800; letter-spacing:.11em; }
    div[data-testid="stMetric"] { background:white; border:1px solid var(--line); padding:16px 18px; border-radius:15px; box-shadow:0 4px 16px rgba(24,45,80,.035); }
    div[data-testid="stMetricValue"] { color:var(--ink); font-family:'Manrope',sans-serif; }
    div[data-testid="stButton"] button[kind="primary"] { border-radius:10px; font-weight:700; }
    div[data-testid="stDownloadButton"] button { border-radius:10px; }
    div[data-testid="stFileUploader"] section { border:1px dashed #afbdd2; border-radius:14px; background:#fbfcff; }
    section[data-testid="stSidebar"] { border-right:1px solid var(--line); background:#fbfcff; }
    .brand { padding:.75rem 0 1rem; }
    .brand-mark { display:inline-flex; width:36px; height:36px; align-items:center; justify-content:center; border-radius:11px; background:#315efb; color:white; font-weight:800; margin-right:.55rem; }
    .brand-title { font-family:'Manrope',sans-serif; font-weight:800; font-size:1rem; color:var(--ink); }
    .brand-subtitle { color:var(--muted); font-size:.76rem; margin:.42rem 0 0 3.15rem; }
    .section-label { color:var(--muted); font-size:.75rem; font-weight:700; text-transform:uppercase; letter-spacing:.1em; margin:.65rem 0; }
    @media (max-width: 700px) { h1 { font-size:1.75rem !important; } .hero { padding:1.35rem; } .block-container { padding-left:1rem; padding-right:1rem; } }
    </style>
    """, unsafe_allow_html=True)


def page_header(section: str, title: str, subtitle: str) -> None:
    st.markdown(
        f'<div class="hero"><div class="eyebrow">CAREER INTELLIGENCE <span> / {section.upper()}</span></div>'
        f'<h1>{title}</h1><p>{subtitle}</p></div>',
        unsafe_allow_html=True,
    )


def brand_sidebar() -> None:
    st.sidebar.markdown(
        '<div class="brand"><div><span class="brand-mark">CI</span>'
        '<span class="brand-title">Career Intelligence</span></div>'
        '<div class="brand-subtitle">Your evidence-led job search workspace</div></div>',
        unsafe_allow_html=True,
    )
