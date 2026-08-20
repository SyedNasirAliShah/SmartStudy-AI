"""
Injects custom CSS so SmartStudy AI has its own visual identity instead
of looking like default Streamlit with different colors. Call
inject_custom_css() once near the top of every page, right after
st.set_page_config().

Design direction: "scholarly notebook" -- deep navy + a highlighter-amber
accent (the color of literally highlighting a textbook passage), paired
with a serif display face for headings (Fraunces) and a clean sans body
face (Inter). Signature element: an amber "highlight stroke" underline
beneath page titles, and an amber tab-marker on the active sidebar item.
"""
import streamlit as st

NAVY = "#1B2A4A"
NAVY_SOFT = "#2C3F66"
AMBER = "#E8A33D"
AMBER_SOFT = "#FBEBD3"
PAPER = "#FAF9F6"
INK = "#1F2430"

CUSTOM_CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,600;9..144,700&family=Inter:wght@400;500;600&display=swap');

html, body, [class*="css"] {{
    font-family: 'Inter', -apple-system, sans-serif;
}}

/* ---- Headings: serif display face + signature amber underline ---- */
h1 {{
    font-family: 'Fraunces', serif !important;
    font-weight: 600 !important;
    color: {NAVY} !important;
    letter-spacing: -0.01em;
    padding-bottom: 0.35rem;
    border-bottom: 4px solid {AMBER};
    display: inline-block;
    margin-bottom: 1.2rem !important;
}}
h2, h3 {{
    font-family: 'Fraunces', serif !important;
    font-weight: 600 !important;
    color: {NAVY} !important;
}}

/* ---- Sidebar: navy-tinted, amber tab-marker on the active page ---- */
[data-testid="stSidebar"] {{
    background-color: {PAPER};
    border-right: 1px solid #E5E1D8;
}}
[data-testid="stSidebarNav"] a {{
    border-radius: 6px;
    font-weight: 500;
    color: {NAVY_SOFT} !important;
}}
[data-testid="stSidebarNav"] a[aria-current="page"] {{
    background-color: {AMBER_SOFT} !important;
    border-left: 4px solid {AMBER};
    color: {NAVY} !important;
    font-weight: 600;
}}

/* ---- Buttons ---- */
.stButton > button, .stFormSubmitButton > button {{
    background-color: {NAVY} !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 500 !important;
    padding: 0.5rem 1.2rem !important;
    transition: background-color 0.15s ease;
}}
.stButton > button:hover, .stFormSubmitButton > button:hover {{
    background-color: {NAVY_SOFT} !important;
}}

/* ---- File uploader: dashed "drop a page in the book" box ---- */
[data-testid="stFileUploaderDropzone"] {{
    background-color: {PAPER} !important;
    border: 2px dashed {NAVY_SOFT} !important;
    border-radius: 10px !important;
}}

/* ---- Info / success / warning callouts get a paper-like card look --- */
[data-testid="stAlert"] {{
    border-radius: 8px !important;
    border-left: 4px solid {AMBER} !important;
}}

/* ---- Chat bubbles (Q&A page) ---- */
[data-testid="stChatMessage"] {{
    border-radius: 12px;
}}

/* ---- Captions in the muted ink tone, not default gray ---- */
[data-testid="stCaptionContainer"], .stCaption {{
    color: {NAVY_SOFT} !important;
}}
</style>
"""


def inject_custom_css():
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
