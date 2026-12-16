"""
SIJ LearnMate AI
Stage 8.1-8.8
Professional UI/UX Design System
"""

import streamlit as st

COLORS = {
    "primary": "#142B50",
    "secondary": "#2563EB",
    "background": "#F4F7FC",
    "surface": "#FFFFFF",
    "text": "#142B50",
    "muted": "#64748B",
    "border": "#DFE7F2",
    "success": "#15803D",
    "warning": "#B45309",
    "danger": "#B91C1C"
}


CSS = """
<style>

/* ==========================================
   8.1 DESIGN SYSTEM
   ========================================== */

:root {
    --lm-primary: #142B50;
    --lm-blue: #2563EB;
    --lm-background: #F4F7FC;
    --lm-surface: #FFFFFF;
    --lm-text: #142B50;
    --lm-muted: #64748B;
    --lm-border: #DFE7F2;
    --lm-radius: 14px;
    --lm-shadow: 0 4px 16px rgba(20,43,80,.06);
}

.stApp {
    background: var(--lm-background);
}

[data-testid="stAppViewContainer"] {
    background: var(--lm-background);
}

[data-testid="stMainBlockContainer"],
.block-container {
    max-width: 1200px;
    padding-top: 3rem;
    padding-bottom: 4rem;
}


/* ==========================================
   8.2 TYPOGRAPHY
   ========================================== */

[data-testid="stMarkdownContainer"] {
    line-height: 1.7;
}

[data-testid="stMain"] h1,
[data-testid="stMain"] h2,
[data-testid="stMain"] h3 {
    color: var(--lm-primary);
    letter-spacing: -.025em;
    font-weight: 700;
}

[data-testid="stMain"] h1 {
    font-size: clamp(1.65rem, 3vw, 2.35rem);
    margin-bottom: .7rem;
}

[data-testid="stMain"] h2 {
    font-size: 1.55rem;
}

[data-testid="stMain"] h3 {
    font-size: 1.2rem;
}

[data-testid="stCaptionContainer"] {
    opacity: .85;
}


/* ==========================================
   8.3 PROFESSIONAL SIDEBAR
   ========================================== */

[data-testid="stSidebar"] {
    background: #142B50;
    border-right: 1px solid #243D60;
}

[data-testid="stSidebar"]
[data-testid="stMarkdownContainer"] {
    color: #E2EAF7;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #FFFFFF;
}

[data-testid="stSidebar"]
[data-testid="stWidgetLabel"] p {
    color: #E2EAF7;
}

[data-testid="stSidebar"] .stRadio label {
    padding: 8px 10px;
    border-radius: 8px;
    transition: background .15s ease;
}

[data-testid="stSidebar"] .stRadio label:hover {
    background: rgba(255,255,255,.09);
}

[data-testid="stSidebar"] .stRadio label p {
    color: #E2EAF7;
}

[data-testid="stSidebar"]
.stRadio label:has(input:checked) {
    background: rgba(93,151,255,.20);
}

[data-testid="stSidebar"] hr {
    border-color: rgba(255,255,255,.15);
}


/* ==========================================
   8.4 CHAT INTERFACE
   ========================================== */

[data-testid="stChatMessage"] {
    border-radius: 16px;
    padding: 1rem;
    margin-bottom: .8rem;
    border: 1px solid #DFE7F2;
    background: #FFFFFF;
    box-shadow: var(--lm-shadow);
}

[data-testid="stChatMessageContent"] {
    min-width: 0;
    overflow-wrap: anywhere;
}

[data-testid="stChatMessageContent"] p {
    line-height: 1.75;
}

[data-testid="stChatInput"] {
    border-radius: 16px;
}

[data-testid="stChatInput"] textarea {
    font-size: .95rem;
}

[data-testid="stChatMessage"] img {
    max-width: 100%;
    height: auto;
    border-radius: 10px;
}

[data-testid="stChatMessage"]
[data-testid="stMarkdownContainer"] table {
    border-radius: 8px;
    overflow: hidden;
}


/* ==========================================
   8.5 BUTTONS AND INTERACTIVE QUIZ
   ========================================== */

.stButton > button,
.stDownloadButton > button {
    border-radius: 10px;
    min-height: 42px;
    padding: .6rem 1rem;
    font-weight: 500;
    transition:
        background .15s ease,
        border-color .15s ease,
        box-shadow .15s ease;
}

.stButton > button:hover:not(:disabled),
.stDownloadButton > button:hover:not(:disabled) {
    border-color: #2563EB;
    box-shadow: 0 3px 10px rgba(37,99,235,.12);
}

button[kind="primary"] {
    background: #2563EB;
    border-color: #2563EB;
    color: #FFFFFF;
}

button[kind="primary"]:hover:not(:disabled) {
    background: #1D4ED8;
    color: #FFFFFF;
}

.stButton > button:disabled {
    opacity: .65;
}

[data-testid="stExpander"] {
    border-radius: 14px;
    background: #FFFFFF;
}

[data-testid="stExpander"] details {
    border-radius: 14px;
    border-color: #DFE7F2;
}

[data-testid="stExpander"] summary {
    padding: .8rem;
}

[data-testid="stAlert"] {
    border-radius: 12px;
}


/* ==========================================
   8.6 LEARNING DASHBOARD
   ========================================== */

[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #DFE7F2;
    border-radius: 14px;
    padding: 1rem;
    min-width: 0;
    box-shadow: var(--lm-shadow);
}

[data-testid="stMetricValue"] {
    font-weight: 700;
    color: #142B50;
    font-size: clamp(1.25rem, 2.5vw, 2rem);
}

[data-testid="stMetricLabel"] {
    color: #64748B;
}

[data-testid="stProgress"] {
    margin-top: .3rem;
    margin-bottom: .7rem;
}

[data-testid="stProgress"]
[role="progressbar"] > div {
    background-color: #2563EB;
}

[data-testid="stDataFrame"] {
    border-radius: 12px;
    overflow: hidden;
}

[data-testid="stVegaLiteChart"] {
    background: #FFFFFF;
    border: 1px solid #DFE7F2;
    border-radius: 12px;
    padding: .6rem;
}

[data-testid="stTabs"] {
    background: transparent;
}

[data-testid="stTabs"] button {
    font-weight: 600;
}


/* ==========================================
   8.7 RESPONSIVE LAYOUT
   ========================================== */

@media (max-width: 768px) {

    .block-container,
    [data-testid="stMainBlockContainer"] {
        padding-left: 1rem;
        padding-right: 1rem;
        padding-top: 2.5rem;
    }

    [data-testid="stChatMessage"] {
        padding: .7rem;
        border-radius: 12px;
    }

    [data-testid="stMetric"] {
        padding: .75rem;
    }

    .stButton > button {
        min-height: 44px;
        white-space: normal;
    }

}

@media (prefers-reduced-motion: reduce) {

    .stButton > button,
    .stRadio label {
        transition: none;
    }

}

button:focus-visible,
textarea:focus-visible,
input:focus-visible {
    outline: 2px solid #2563EB;
    outline-offset: 2px;
}


/* ==========================================
   LEARNMATE BRAND COMPONENTS
   ========================================== */

.lm-hero {
    background: linear-gradient(
        125deg, #142B50, #1D4073
    );
    color: #FFFFFF;
    padding: 32px;
    border-radius: 18px;
    margin-bottom: 24px;
}

.lm-hero-label {
    color: #B5C8E5;
    font-size: .75rem;
    font-weight: 600;
    letter-spacing: .08em;
}

.lm-hero-title {
    font-size: clamp(1.5rem, 3vw, 2.4rem);
    font-weight: 700;
    margin: 12px 0;
    line-height: 1.25;
}

.lm-hero-description {
    color: #DFE9F7;
    font-size: .95rem;
    line-height: 1.7;
}

.lm-footer {
    color: #64748B;
    text-align: center;
    font-size: .78rem;
    padding: 20px 0;
    border-top: 1px solid #DFE7F2;
    margin-top: 24px;
}

</style>
"""


def apply_theme():

    st.markdown(
        CSS,
        unsafe_allow_html=True
    )


def render_hero():

    st.markdown(
        """
        <div class="lm-hero">
            <div class="lm-hero-label">
                YOUR PERSONAL LEARNING COMPANION
            </div>
            <div class="lm-hero-title">
                Belajar lebih cerdas,
                berkembang setiap hari.
            </div>
            <div class="lm-hero-description">
                Temukan materi pembelajaran,
                latihan adaptif, dan asisten belajar
                berdasarkan sumber buku yang tersedia.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


def render_footer():

    st.markdown(
        """
        <div class="lm-footer">
            SIJ LearnMate AI |
            Adaptive Learning & Knowledge Retrieval
        </div>
        """,
        unsafe_allow_html=True
    )

