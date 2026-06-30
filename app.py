import streamlit as st
import fitz  # PyMuPDF
import pdfplumber
import io
import os
import re
import pandas as pd
from groq import Groq
from dotenv import load_dotenv
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.utils import simpleSplit
from difflib import SequenceMatcher

load_dotenv()

# ─────────────────────────────────────────────
# 1. CORE AI SETUP
# ─────────────────────────────────────────────
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
if not GROQ_API_KEY:
    st.error("⚠️ GROQ_API_KEY not found. Please set it in your .env file or environment variables.")
    st.stop()
client = Groq(api_key=GROQ_API_KEY)
MODEL_NAME = "llama-3.3-70b-versatile"

# ─────────────────────────────────────────────
# 2. PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="DocuMine | Hassan Raza",
    layout="wide",
    page_icon="📄",
    initial_sidebar_state="expanded"
)

# ─────────────────────────────────────────────
# 3. CLEAN LIGHT THEME CSS
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=Fira+Code:wght@400;500&display=swap');

/* ═══════════════════════════════════════
   ROOT VARIABLES
═══════════════════════════════════════ */
:root {
    --bg:          #e8edf2;
    --surface:     #eef1f6;
    --blue:        #3b82f6;
    --blue-dark:   #2563eb;
    --blue-light:  #dbeafe;
    --txt1:        #0f172a;
    --txt2:        #334155;
    --txt3:        #64748b;
    --txt4:        #94a3b8;
    --neu-out: 6px 6px 14px #c5cad1, -6px -6px 14px #ffffff;
    --neu-in:  inset 4px 4px 10px #c5cad1, inset -4px -4px 10px #ffffff;
    --neu-btn: 4px 4px 10px #c0c6ce, -4px -4px 10px #ffffff;
    --r:  16px;
    --rs: 10px;
}

/* ═══════════════════════════════════════
   GLOBAL RESET — kill Streamlit dark mode
═══════════════════════════════════════ */
html, body { background: var(--bg) !important; }

.stApp {
    background-color: var(--bg) !important;
    color: var(--txt1) !important;
    font-family: 'Inter', sans-serif !important;
}

/* Every text element → dark */
.stApp p,
.stApp span,
.stApp div,
.stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5, .stApp h6,
.stApp li, .stApp ul, .stApp ol, .stApp a,
.stApp label,
.stMarkdown, .stMarkdown *,
[data-testid="stMarkdownContainer"],
[data-testid="stMarkdownContainer"] * {
    color: var(--txt1) !important;
    font-family: 'Inter', sans-serif !important;
}

/* ═══════════════════════════════════════
   INPUT FIELDS — text + placeholder
═══════════════════════════════════════ */
input, textarea, select,
.stTextInput input,
.stTextArea textarea,
[data-baseweb="input"] input,
[data-baseweb="textarea"] textarea {
    color: var(--txt1) !important;
    background: var(--surface) !important;
    border: 1.5px solid #d1d8e2 !important;
    border-radius: var(--rs) !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 14px !important;
    box-shadow: var(--neu-in) !important;
    caret-color: var(--blue) !important;
}

input::placeholder,
textarea::placeholder {
    color: #94a3b8 !important;
    opacity: 1 !important;
}

input:focus, textarea:focus {
    border-color: var(--blue) !important;
    outline: none !important;
    box-shadow: var(--neu-in), 0 0 0 3px rgba(59,130,246,0.15) !important;
}

/* Widget labels */
[data-testid="stWidgetLabel"] p,
[data-testid="stWidgetLabel"] label,
.stTextInput label, .stTextArea label,
.stSelectbox label, .stFileUploader label,
.stNumberInput label, .stSlider label {
    color: var(--txt2) !important;
    font-weight: 600 !important;
    font-size: 13px !important;
}

/* ═══════════════════════════════════════
   SELECTBOX
═══════════════════════════════════════ */
[data-baseweb="select"] *,
[data-baseweb="menu"] *,
[role="listbox"] * {
    color: var(--txt1) !important;
    background: var(--surface) !important;
}
[data-baseweb="select"] > div {
    background: var(--surface) !important;
    border: 1.5px solid #d1d8e2 !important;
    border-radius: var(--rs) !important;
    box-shadow: var(--neu-in) !important;
    color: var(--txt1) !important;
}

/* ═══════════════════════════════════════
   SIDEBAR — force visible on mobile
═══════════════════════════════════════ */
[data-testid="stSidebar"] {
    background: var(--surface) !important;
    border-right: 1px solid #d4dae3 !important;
    min-width: 260px !important;
}
[data-testid="stSidebar"] *,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: var(--txt1) !important;
}

/* Sidebar collapse button — make it always visible & styled */
[data-testid="collapsedControl"],
button[kind="header"] {
    display: flex !important;
    visibility: visible !important;
    background: var(--blue) !important;
    color: #fff !important;
    border-radius: 50% !important;
    width: 40px !important;
    height: 40px !important;
    align-items: center !important;
    justify-content: center !important;
    box-shadow: 0 4px 12px rgba(59,130,246,0.4) !important;
    border: none !important;
    position: fixed !important;
    top: 14px !important;
    left: 14px !important;
    z-index: 9999 !important;
}
[data-testid="collapsedControl"] svg,
button[kind="header"] svg {
    color: #fff !important;
    fill: #fff !important;
}

/* Mobile panel card shown below hero */
.mobile-panel {
    display: none;
    background: var(--surface);
    box-shadow: var(--neu-out);
    border-radius: var(--r);
    padding: 20px;
    margin-bottom: 24px;
    border-left: 4px solid var(--blue);
}
@media (max-width: 768px) {
    .mobile-panel { display: block !important; }
    /* Keep sidebar toggle button always on top */
    [data-testid="collapsedControl"] {
        top: 10px !important;
        left: 10px !important;
    }
}

/* ═══════════════════════════════════════
   BUTTONS
═══════════════════════════════════════ */
.stButton > button {
    background: var(--surface) !important;
    box-shadow: var(--neu-btn) !important;
    border: none !important;
    border-radius: var(--rs) !important;
    color: var(--blue) !important;
    font-weight: 700 !important;
    font-size: 14px !important;
    height: 48px !important;
    transition: all 0.2s ease !important;
    font-family: 'Inter', sans-serif !important;
}
.stButton > button:hover {
    box-shadow: var(--neu-in) !important;
    color: var(--blue-dark) !important;
    transform: translateY(1px) !important;
}
.stButton > button p, .stButton > button span {
    color: var(--blue) !important;
}

.stDownloadButton > button {
    background: var(--blue-light) !important;
    color: var(--blue-dark) !important;
    border: none !important;
    border-radius: var(--rs) !important;
    font-weight: 600 !important;
    box-shadow: var(--neu-btn) !important;
}
.stDownloadButton > button p,
.stDownloadButton > button span {
    color: var(--blue-dark) !important;
}

/* ═══════════════════════════════════════
   TABS
═══════════════════════════════════════ */
.stTabs [data-baseweb="tab-list"] {
    background: var(--surface);
    box-shadow: var(--neu-out);
    border-radius: var(--r);
    padding: 8px;
    gap: 6px;
    flex-wrap: wrap;
}
.stTabs [data-baseweb="tab"] {
    background: transparent !important;
    border: none !important;
    border-radius: var(--rs) !important;
    font-weight: 600 !important;
    font-size: 13px !important;
    padding: 10px 14px !important;
    transition: all 0.2s ease !important;
}
.stTabs [data-baseweb="tab"] p,
.stTabs [data-baseweb="tab"] span,
.stTabs [data-baseweb="tab"] div {
    color: var(--txt2) !important;
}
.stTabs [aria-selected="true"] {
    background: var(--blue) !important;
    box-shadow: 0 4px 12px rgba(59,130,246,0.35) !important;
}
.stTabs [aria-selected="true"] p,
.stTabs [aria-selected="true"] span,
.stTabs [aria-selected="true"] div {
    color: #ffffff !important;
}

/* ═══════════════════════════════════════
   EXPANDERS — fix arrow/label overlap
═══════════════════════════════════════ */
[data-testid="stExpander"] {
    background: var(--surface) !important;
    box-shadow: var(--neu-out) !important;
    border-radius: var(--rs) !important;
    border: none !important;
    overflow: hidden !important;
}

/* The clickable summary row */
[data-testid="stExpander"] summary {
    display: flex !important;
    align-items: center !important;
    gap: 10px !important;
    padding: 14px 18px !important;
    background: var(--surface) !important;
    list-style: none !important;
    cursor: pointer !important;
    border-radius: var(--rs) !important;
}

/* Hide the default browser/streamlit marker completely */
[data-testid="stExpander"] summary::-webkit-details-marker { display: none !important; }
[data-testid="stExpander"] summary::marker              { display: none !important; }
[data-testid="stExpander"] summary::before              { display: none !important; }

/* The inner label paragraph */
[data-testid="stExpander"] summary p,
[data-testid="stExpander"] summary span,
[data-testid="stExpander"] summary * {
    color: var(--txt1) !important;
    font-weight: 600 !important;
    font-size: 14px !important;
    background: transparent !important;
    margin: 0 !important;
    padding: 0 !important;
    /* Prevent any text overlap */
    position: static !important;
    display: inline !important;
}

/* The SVG chevron Streamlit injects — keep it, just colour it */
[data-testid="stExpander"] summary svg {
    flex-shrink: 0 !important;
    color: var(--txt3) !important;
    fill: var(--txt3) !important;
}

details > summary { list-style: none !important; }

/* ═══════════════════════════════════════
   ALERTS / INFO / SUCCESS
═══════════════════════════════════════ */
[data-testid="stAlert"],
.stAlert,
[data-testid="stNotification"] {
    background: var(--surface) !important;
    box-shadow: var(--neu-out) !important;
    border-radius: var(--rs) !important;
    border-left: 4px solid var(--blue) !important;
}
[data-testid="stAlert"] *,
.stAlert *,
[data-testid="stNotification"] * {
    color: var(--txt1) !important;
}

/* ═══════════════════════════════════════
   FILE UPLOADER
═══════════════════════════════════════ */
[data-testid="stFileUploader"] {
    background: var(--surface) !important;
    box-shadow: var(--neu-out) !important;
    border-radius: var(--r) !important;
    padding: 20px !important;
    border: 2px dashed #c8d0dc !important;
}
[data-testid="stFileUploader"] *,
[data-testid="stFileDropzoneInstructions"] *,
[data-testid="stFileUploader"] span,
[data-testid="stFileUploader"] p {
    color: var(--txt2) !important;
}

/* ═══════════════════════════════════════
   CODE BLOCKS
═══════════════════════════════════════ */
.stCodeBlock, pre, code {
    background: #f1f5f9 !important;
    border-radius: var(--rs) !important;
    color: var(--txt1) !important;
}
.stCodeBlock * { color: var(--txt1) !important; }

/* ═══════════════════════════════════════
   CAPTIONS + SMALL TEXT
═══════════════════════════════════════ */
[data-testid="stCaptionContainer"] *,
.stCaption, .stCaption * {
    color: var(--txt3) !important;
}

/* ═══════════════════════════════════════
   PROGRESS BAR
═══════════════════════════════════════ */
.stProgress > div > div > div {
    background: linear-gradient(90deg, var(--blue), #60a5fa) !important;
    border-radius: 100px !important;
}
.stProgress > div > div {
    background: var(--surface) !important;
    box-shadow: var(--neu-in) !important;
    border-radius: 100px !important;
}
[data-testid="stProgressLabel"] { color: var(--txt2) !important; }

/* ═══════════════════════════════════════
   DIVIDERS
═══════════════════════════════════════ */
hr { border-color: #d1d8e0 !important; }

/* ═══════════════════════════════════════
   HIDE STREAMLIT CHROME
═══════════════════════════════════════ */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 2rem !important; max-width: 1280px; }

/* ═══════════════════════════════════════
   CUSTOM COMPONENTS
═══════════════════════════════════════ */
.hero {
    background: var(--surface);
    box-shadow: var(--neu-out);
    border-radius: 24px;
    padding: 48px 32px;
    text-align: center;
    margin-bottom: 32px;
}
.hero-title {
    font-size: 50px;
    font-weight: 800;
    color: var(--txt1) !important;
    letter-spacing: -2px;
    margin: 0;
    line-height: 1.1;
    font-family: 'Inter', sans-serif;
}
.hero-title .blue { color: var(--blue) !important; }
.hero-title .light { color: var(--txt3) !important; font-weight: 300; }
.hero-badge {
    display: inline-block;
    padding: 6px 20px;
    background: var(--blue);
    color: #fff !important;
    border-radius: 100px;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 2px;
    text-transform: uppercase;
    margin-top: 16px;
    box-shadow: 0 4px 14px rgba(59,130,246,0.4);
}
.hero-sub {
    color: var(--txt2) !important;
    margin-top: 16px;
    font-size: 16px;
    max-width: 600px;
    margin-left: auto;
    margin-right: auto;
}

.stat-card {
    background: var(--surface);
    box-shadow: var(--neu-out);
    border-radius: var(--r);
    padding: 28px 20px;
    text-align: center;
    transition: all 0.25s ease;
}
.stat-card:hover { box-shadow: var(--neu-in); }
.stat-lbl {
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    color: var(--txt3) !important;
    margin-bottom: 8px;
    font-family: 'Inter', sans-serif;
}
.stat-val {
    font-size: 36px;
    font-weight: 800;
    color: var(--blue) !important;
    font-family: 'Inter', sans-serif;
}

.sec-label {
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    color: var(--blue) !important;
    margin-bottom: 14px;
    font-family: 'Inter', sans-serif;
}

.sidebar-ttl {
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 2px;
    text-transform: uppercase;
    color: var(--txt3) !important;
    margin: 16px 0 8px;
    font-family: 'Inter', sans-serif;
}

/* Chat bubbles */
.chat-wrap { max-height: 420px; overflow-y: auto; padding: 8px; }
.chat-user {
    background: var(--blue);
    color: #fff !important;
    border-radius: 18px 18px 4px 18px;
    padding: 12px 18px;
    margin: 6px 0 6px auto;
    max-width: 75%;
    font-size: 14px;
    box-shadow: 0 4px 12px rgba(59,130,246,0.25);
    display: table;
    margin-left: auto;
}
.chat-ai {
    background: var(--surface);
    color: var(--txt1) !important;
    border-radius: 18px 18px 18px 4px;
    padding: 12px 18px;
    margin: 6px 0;
    max-width: 80%;
    font-size: 14px;
    box-shadow: var(--neu-out);
    display: table;
}

/* Summary / comparison result card */
.result-card {
    background: var(--surface);
    box-shadow: var(--neu-out);
    border-radius: var(--r);
    padding: 28px;
    border-left: 4px solid var(--blue);
}
.result-card p, .result-card * { color: var(--txt1) !important; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# 4. SESSION STATE
# ─────────────────────────────────────────────
DEFAULTS = {
    'master_text': "",
    'file_vault': {},
    'image_vault': [],
    'table_vault': {},
    'stats': {"words": 0, "pages": 0, "files": 0},
    'chat_history': [],
    'latex_output': "",
    'summary': "",
}
for k, v in DEFAULTS.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ─────────────────────────────────────────────
# 5. UTILITIES
# ─────────────────────────────────────────────
def hybrid_extract(file_bytes: bytes) -> str:
    text = ""
    try:
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            for page in pdf.pages:
                raw = page.extract_text(layout=True, x_tolerance=2, y_tolerance=2)
                if raw:
                    raw = re.sub(r'([a-zA-Z0-9])\s*([\^²³⁴⁵⁶⁷⁸⁹⁰])', r'\1\2', raw)
                    text += raw + "\n\n"
    except Exception as e:
        text = f"[Extraction error: {e}]"
    return text


def extract_tables(file_bytes: bytes) -> list:
    """Extract tables — returns list of (label, DataFrame)."""
    tables = []
    try:
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            for i, page in enumerate(pdf.pages):
                for raw_t in page.extract_tables():
                    if not raw_t or len(raw_t) < 2:
                        continue
                    header = [str(h).strip() if h else f"Col{j}"
                              for j, h in enumerate(raw_t[0])]
                    rows = raw_t[1:]
                    df = pd.DataFrame(rows, columns=header)
                    tables.append((f"Page {i + 1}", df))
    except Exception:
        pass
    return tables


def create_pdf(text: str, title: str) -> io.BytesIO:
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=letter)
    w, h = letter
    c.setFillColorRGB(0.23, 0.51, 0.96)
    c.rect(0, h - 70, w, 70, fill=True, stroke=False)
    c.setFillColorRGB(1, 1, 1)
    c.setFont("Helvetica-Bold", 18)
    c.drawString(50, h - 44, title)
    c.setFont("Helvetica", 9)
    c.drawRightString(w - 50, h - 44, "Authorized by: HASSAN RAZA")
    y = h - 100
    c.setFillColorRGB(0.12, 0.16, 0.24)
    c.setFont("Helvetica", 11)
    for line in text.split('\n'):
        for seg in simpleSplit(line, "Helvetica", 11, w - 100):
            if y < 60:
                c.showPage()
                y = h - 60
                c.setFont("Helvetica", 11)
                c.setFillColorRGB(0.12, 0.16, 0.24)
            c.drawString(50, y, seg)
            y -= 16
    c.save()
    buf.seek(0)
    return buf


def ai_call(system: str, user: str, max_tokens: int = 2048) -> str:
    try:
        res = client.chat.completions.create(
            model=MODEL_NAME,
            max_tokens=max_tokens,
            messages=[{"role": "system", "content": system},
                      {"role": "user",   "content": user}]
        )
        return res.choices[0].message.content
    except Exception as e:
        return f"⚠️ AI Error: {e}"


def compare_texts(a: str, b: str) -> dict:
    sim = SequenceMatcher(None, a, b).ratio()
    wa, wb = set(a.lower().split()), set(b.lower().split())
    return {
        "similarity": round(sim * 100, 1),
        "common":     len(wa & wb),
        "only_a":     len(wa - wb),
        "only_b":     len(wb - wa),
    }

# ─────────────────────────────────────────────
# 6. HERO
# ─────────────────────────────────────────────
st.markdown("""
<div class="hero">
  <p class="sec-label">Next-Gen Document Intelligence</p>
  <h1 class="hero-title">
    DocuMine <span class="blue">Ultra</span>
    <span class="light"> v12.0</span>
  </h1>
  <div class="hero-badge">✦ Designed &amp; Engineered by Hassan Raza</div>
  <p class="hero-sub">
    Advanced PDF analysis — extract, compare, chat, and export with AI-powered precision.
  </p>
</div>
""", unsafe_allow_html=True)

# ── Mobile notice panel (only visible on small screens via CSS) ──
st.markdown("""
<div class="mobile-panel">
  <p style="margin:0 0 6px; font-weight:700; font-size:13px; color:#3b82f6; letter-spacing:1px; text-transform:uppercase;">
    📱 Mobile Tip
  </p>
  <p style="margin:0; font-size:13px; color:#334155; line-height:1.6;">
    Tap the <b>▶ arrow button</b> at the top-left corner to open the
    <b>System Panel</b> — it has Find &amp; Replace, PDF export, and session controls.
  </p>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# 7. SIDEBAR
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown(
        "<div style='text-align:center;padding:8px 0 4px'>"
        "<span style='font-size:30px'>📄</span><br>"
        "<b style='font-size:16px;color:#0f172a'>System Panel</b></div>",
        unsafe_allow_html=True
    )
    st.divider()

    st.markdown("<div class='sidebar-ttl'>🔍 Find &amp; Replace</div>", unsafe_allow_html=True)
    search_term  = st.text_input("Find term",    placeholder="Search...",      key="s_find")
    replace_term = st.text_input("Replace with", placeholder="Replacement...", key="s_repl")
    if st.button("⚡ Apply Changes", use_container_width=True):
        if search_term and st.session_state.master_text:
            n = st.session_state.master_text.count(search_term)
            st.session_state.master_text = st.session_state.master_text.replace(search_term, replace_term)
            st.toast(f"✅ Replaced {n} occurrence(s)!")
        elif not search_term:
            st.warning("Enter a search term first.")
        else:
            st.warning("No document loaded yet.")

    st.divider()
    st.markdown("<div class='sidebar-ttl'>📦 Export</div>", unsafe_allow_html=True)
    final_name = st.text_input("Report title", "Technical_Report", key="s_title")
    if st.session_state.master_text:
        st.download_button("📥 Download PDF", create_pdf(st.session_state.master_text, final_name),
                           file_name=f"{final_name}.pdf", use_container_width=True)
        st.download_button("📄 Export .txt", st.session_state.master_text.encode(),
                           file_name=f"{final_name}.txt", use_container_width=True)
    else:
        st.caption("Load a document first.")

    st.divider()
    if st.button("🗑️ Clear All Data", use_container_width=True):
        for k, v in DEFAULTS.items():
            st.session_state[k] = v
        st.toast("Session cleared!")
        st.rerun()

# ─────────────────────────────────────────────
# 8. FILE UPLOAD
# ─────────────────────────────────────────────

# ── Mobile Tools Panel (expander — always accessible) ──
with st.expander("⚙️ Tools — Find & Replace · Export · Clear", expanded=False):
    mc1, mc2 = st.columns(2)
    with mc1:
        st.markdown("**🔍 Find & Replace**")
        m_search  = st.text_input("Find",    placeholder="Search term...",  key="m_find")
        m_replace = st.text_input("Replace", placeholder="Replace with...", key="m_repl")
        if st.button("⚡ Apply", use_container_width=True, key="m_apply"):
            if m_search and st.session_state.master_text:
                n = st.session_state.master_text.count(m_search)
                st.session_state.master_text = st.session_state.master_text.replace(m_search, m_replace)
                st.toast(f"✅ Replaced {n} occurrence(s)!")
            else:
                st.warning("No search term or document loaded.")
    with mc2:
        st.markdown("**📦 Export**")
        m_title = st.text_input("Report title", "Technical_Report", key="m_title")
        if st.session_state.master_text:
            st.download_button("📥 Download PDF",
                               create_pdf(st.session_state.master_text, m_title),
                               file_name=f"{m_title}.pdf",
                               use_container_width=True, key="m_pdf")
            st.download_button("📄 Export .txt",
                               st.session_state.master_text.encode(),
                               file_name=f"{m_title}.txt",
                               use_container_width=True, key="m_txt")
        else:
            st.caption("Load a document first to enable exports.")
        if st.button("🗑️ Clear Session", use_container_width=True, key="m_clear"):
            for k, v in DEFAULTS.items():
                st.session_state[k] = v
            st.toast("Session cleared!")
            st.rerun()

st.markdown("<p class='sec-label'>📂 Document Upload</p>", unsafe_allow_html=True)
files = st.file_uploader(
    "Drop your PDFs here",
    type="pdf",
    accept_multiple_files=True,
    label_visibility="collapsed"
)

if files:
    if st.button("🚀 Extract & Analyze", use_container_width=False):
        st.session_state.master_text = ""
        st.session_state.file_vault  = {}
        st.session_state.image_vault = []
        st.session_state.table_vault = {}
        total_pages = total_words = 0

        prog   = st.progress(0, text="Initializing...")
        status = st.empty()

        for i, f in enumerate(files):
            status.info(f"🔄 Processing **{f.name}** …")
            fb = f.read()

            # text
            extracted = hybrid_extract(fb)
            st.session_state.file_vault[f.name] = extracted
            st.session_state.master_text += (
                f"\n\n{'─'*30}\nSOURCE: {f.name}\n{'─'*30}\n\n{extracted}"
            )
            total_words += len(extracted.split())

            # tables
            tbls = extract_tables(fb)
            if tbls:
                st.session_state.table_vault[f.name] = tbls

            # images
            try:
                doc = fitz.open(stream=fb, filetype="pdf")
                total_pages += len(doc)
                for page in doc:
                    for info in page.get_images(full=True):
                        try:
                            pix = doc.extract_image(info[0])
                            if pix and "image" in pix:
                                pix["origin"] = f.name
                                st.session_state.image_vault.append(pix)
                        except Exception:
                            pass
                doc.close()
            except Exception as e:
                st.warning(f"Image extraction issue in {f.name}: {e}")

            prog.progress((i + 1) / len(files), text=f"Processed {i+1}/{len(files)} files…")

        st.session_state.stats = {"words": total_words, "pages": total_pages, "files": len(files)}
        status.empty(); prog.empty()
        st.success(f"✅ Done — {len(files)} file(s), {total_pages} pages, {total_words:,} words.")

# ─────────────────────────────────────────────
# 9. TABS
# ─────────────────────────────────────────────
if st.session_state.file_vault:
    TAB_NAMES = ["📊 Stats","📂 Extracts","🖋️ Editor",
                 "🗃️ Tables","📐 LaTeX","🤖 AI Chat",
                 "📝 Summary","⚖️ Compare","🖼️ Media"]
    tabs = st.tabs(TAB_NAMES)

    # ── 1. STATS ──────────────────────────────
    with tabs[0]:
        st.markdown("<p class='sec-label'>Document Statistics</p>", unsafe_allow_html=True)
        s = st.session_state.stats
        c1, c2, c3, c4, c5 = st.columns(5)
        for col, lbl, val in [
            (c1, "Files",  s["files"]),
            (c2, "Pages",  s["pages"]),
            (c3, "Words",  f"{s['words']:,}"),
            (c4, "Images", len(st.session_state.image_vault)),
            (c5, "Tables", sum(len(v) for v in st.session_state.table_vault.values())),
        ]:
            with col:
                st.markdown(
                    f"<div class='stat-card'>"
                    f"<div class='stat-lbl'>{lbl}</div>"
                    f"<div class='stat-val'>{val}</div></div>",
                    unsafe_allow_html=True
                )

    # ── 2. EXTRACTS ───────────────────────────
    with tabs[1]:
        st.markdown("<p class='sec-label'>Extracted File Contents</p>", unsafe_allow_html=True)
        for name, text in st.session_state.file_vault.items():
            with st.expander(f"📄 {name}  —  {len(text.split()):,} words"):
                st.code(text[:6000], language="text")
                if len(text) > 6000:
                    st.caption(f"Showing first 6,000 of {len(text):,} characters.")
                st.download_button(f"💾 Save {name}.txt", text.encode(),
                                   file_name=f"{name}.txt", key=f"dl_{name}")

    # ── 3. EDITOR ─────────────────────────────
    with tabs[2]:
        st.markdown("<p class='sec-label'>Live Document Editor</p>", unsafe_allow_html=True)
        st.session_state.master_text = st.text_area(
            "editor", st.session_state.master_text,
            height=560, label_visibility="collapsed"
        )
        st.caption(f"Word count: **{len(st.session_state.master_text.split()):,}**")

    # ── 4. TABLES ─────────────────────────────
    with tabs[3]:
        st.markdown("<p class='sec-label'>Extracted Tables</p>", unsafe_allow_html=True)
        if st.session_state.table_vault:
            for fname, tbl_list in st.session_state.table_vault.items():
                st.markdown(f"**📄 {fname}**")
                for lbl, df in tbl_list:
                    with st.expander(f"🗃️ Table — {lbl}"):
                        st.dataframe(df, use_container_width=True)
                        st.download_button(
                            "⬇️ Download CSV",
                            df.to_csv(index=False).encode(),
                            file_name=f"table_{lbl.replace(' ','_')}.csv",
                            key=f"csv_{fname}_{lbl}"
                        )
        else:
            st.info("No structured tables found in the uploaded PDFs.")

    # ── 5. LATEX ──────────────────────────────
    with tabs[4]:
        st.markdown("<p class='sec-label'>Formula → LaTeX Converter</p>", unsafe_allow_html=True)
        col_in, col_out = st.columns(2)
        with col_in:
            m_input = st.text_area(
                "Paste raw formula or equation text:",
                height=200,
                placeholder="e.g.  x squared plus 2x plus 1 equals 0"
            )
            if st.button("✨ Convert to LaTeX", use_container_width=True):
                with st.spinner("Converting…"):
                    st.session_state.latex_output = ai_call(
                        "You are a LaTeX expert. Convert the mathematical expression to valid LaTeX. "
                        "Output ONLY the LaTeX code — no explanation, no markdown fences, no dollar signs.",
                        m_input
                    )
        with col_out:
            if st.session_state.latex_output:
                st.markdown("**Rendered Output:**")
                try:
                    st.latex(st.session_state.latex_output.strip().replace("$$","").replace("$",""))
                except Exception:
                    st.warning("Render failed — check raw code below.")
                st.markdown("**Raw LaTeX:**")
                st.code(st.session_state.latex_output, language="latex")
                st.download_button("⬇️ Save .tex",
                                   st.session_state.latex_output.encode(),
                                   file_name="formula.tex")

    # ── 6. AI CHAT ────────────────────────────
    with tabs[5]:
        st.markdown("<p class='sec-label'>Chat With Your Document</p>", unsafe_allow_html=True)

        # Render history
        chat_html = "<div class='chat-wrap'>"
        for msg in st.session_state.chat_history:
            cls  = "chat-user" if msg["role"] == "user" else "chat-ai"
            icon = "🧑" if msg["role"] == "user" else "🤖"
            chat_html += f"<div class='{cls}'>{icon} {msg['content']}</div>"
        chat_html += "</div>"
        st.markdown(chat_html, unsafe_allow_html=True)

        q_col, btn_col = st.columns([6, 1])
        with q_col:
            query = st.text_input("chat_q", placeholder="e.g. What are the key findings?",
                                  label_visibility="collapsed")
        with btn_col:
            send = st.button("Send ➤", use_container_width=True)

        if st.button("🗑️ Clear Chat"):
            st.session_state.chat_history = []
            st.rerun()

        if send and query.strip():
            st.session_state.chat_history.append({"role": "user", "content": query})
            ctx = st.session_state.master_text[:12000]
            msgs = [{"role": "system",
                     "content": f"You are a precise document assistant. "
                                f"Answer ONLY from this document:\n\n{ctx}"}]
            msgs += st.session_state.chat_history[-8:]
            with st.spinner("Thinking…"):
                try:
                    res = client.chat.completions.create(
                        model=MODEL_NAME, max_tokens=1024, messages=msgs)
                    answer = res.choices[0].message.content
                except Exception as e:
                    answer = f"⚠️ Error: {e}"
            st.session_state.chat_history.append({"role": "assistant", "content": answer})
            st.rerun()

    # ── 7. SUMMARY ────────────────────────────
    with tabs[6]:
        st.markdown("<p class='sec-label'>AI-Powered Summary</p>", unsafe_allow_html=True)
        level = st.selectbox("Detail level:",
                             ["Brief (3–5 bullets)", "Standard (1 paragraph)", "Detailed (full analysis)"])
        if st.button("📝 Generate Summary", use_container_width=False):
            prompts = {
                "Brief (3–5 bullets)":        "Summarize this document in 3-5 concise bullet points.",
                "Standard (1 paragraph)":     "Write a clear 1-paragraph executive summary.",
                "Detailed (full analysis)":   "Provide a detailed analysis: overview, key themes, data points, conclusions, recommendations.",
            }
            with st.spinner("Generating summary…"):
                st.session_state.summary = ai_call(
                    "You are an expert document analyst for Hassan Raza. Be accurate and well-structured.",
                    f"{prompts[level]}\n\nDOCUMENT:\n{st.session_state.master_text[:14000]}"
                )

        if st.session_state.summary:
            st.markdown(
                f"<div class='result-card'>"
                f"<p class='sec-label'>Summary</p>"
                f"<p style='line-height:1.9;white-space:pre-wrap'>{st.session_state.summary}</p>"
                f"</div>",
                unsafe_allow_html=True
            )
            st.download_button("⬇️ Export Summary",
                               st.session_state.summary.encode(), file_name="summary.txt")

    # ── 8. COMPARE ────────────────────────────
    with tabs[7]:
        st.markdown("<p class='sec-label'>Compare Two Documents</p>", unsafe_allow_html=True)
        names = list(st.session_state.file_vault.keys())
        if len(names) < 2:
            st.info("Upload at least 2 PDFs to enable comparison.")
        else:
            ca, cb = st.columns(2)
            with ca: doc_a = st.selectbox("Document A:", names, key="cmp_a")
            with cb:
                opts_b = [n for n in names if n != doc_a]
                doc_b  = st.selectbox("Document B:", opts_b, key="cmp_b")

            if st.button("⚖️ Run Comparison", use_container_width=False):
                ta = st.session_state.file_vault.get(doc_a, "")
                tb = st.session_state.file_vault.get(doc_b, "")
                r  = compare_texts(ta, tb)
                c1, c2, c3, c4 = st.columns(4)
                for col, lbl, val in [
                    (c1, "Similarity %",  f"{r['similarity']}%"),
                    (c2, "Common Words",  f"{r['common']:,}"),
                    (c3, f"Only in A",    f"{r['only_a']:,}"),
                    (c4, f"Only in B",    f"{r['only_b']:,}"),
                ]:
                    with col:
                        st.markdown(
                            f"<div class='stat-card'><div class='stat-lbl'>{lbl}</div>"
                            f"<div class='stat-val'>{val}</div></div>",
                            unsafe_allow_html=True
                        )
                with st.spinner("AI is analyzing differences…"):
                    diff = ai_call(
                        "You are a document comparison specialist for Hassan Raza.",
                        f"Compare these two documents — highlight key differences, similarities, "
                        f"and what each uniquely covers.\n\nA ({doc_a}):\n{ta[:5000]}\n\nB ({doc_b}):\n{tb[:5000]}"
                    )
                st.markdown(
                    f"<div class='result-card'>"
                    f"<p class='sec-label'>AI Comparison Analysis</p>"
                    f"<p style='line-height:1.9;white-space:pre-wrap'>{diff}</p>"
                    f"</div>",
                    unsafe_allow_html=True
                )

    # ── 9. MEDIA ──────────────────────────────
    with tabs[8]:
        st.markdown("<p class='sec-label'>Extracted Images</p>", unsafe_allow_html=True)
        if st.session_state.image_vault:
            cols = st.columns(4)
            for idx, img in enumerate(st.session_state.image_vault):
                with cols[idx % 4]:
                    st.image(img["image"], use_container_width=True)
                    st.caption(f"📄 {img.get('origin','?')} · {img.get('ext','img').upper()}")
        else:
            st.info("No images found in the uploaded documents.")

else:
    st.markdown("""
    <div style='text-align:center;padding:60px 20px;opacity:0.55'>
      <div style='font-size:64px'>📂</div>
      <h3 style='color:#334155;font-weight:600;margin-top:16px'>No documents loaded</h3>
      <p style='color:#64748b'>Upload one or more PDF files above and click
      <b>Extract &amp; Analyze</b> to begin.</p>
    </div>
    """, unsafe_allow_html=True)