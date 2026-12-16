import streamlit as st
import json

from pathlib import Path
from streamlit_option_menu import option_menu
from knowledge_retrieval import load_knowledge
from subject_catalog import get_subject_catalog


def apply_design():

    st.markdown("""
    <style>

    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    .stApp {
        background: #F5F7FC !important;
        color: #17243D;
    }

    .stApp, button, input, textarea {
        font-family: 'Plus Jakarta Sans',
                     Arial, sans-serif;
    }

    [data-testid="stSidebar"] {
        background: #101D35 !important;
        border-right: none !important;
    }

    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] h4 {
        color: #E2E8F0 !important;
    }

    [data-testid="stSidebar"]
    [data-baseweb="select"] {
        color: #17243D !important;
    }

    [data-testid="stSidebar"]
    [data-testid="stMetricValue"] {
        color: #FFFFFF !important;
    }

    [data-testid="stSidebar"]
    [data-testid="stMarkdownContainer"] {
        color: #E2E8F0;
    }

    [data-testid="stHeader"] {
        background: #F5F7FC !important;
    }

    .block-container {
        padding-top: 2.5rem !important;
        padding-bottom: 3rem !important;
        max-width: 1250px;
    }

    h1, h2, h3 {
        font-weight: 700 !important;
        letter-spacing: -0.6px;
    }

    .stButton button {
        border-radius: 10px !important;
        font-weight: 600 !important;
        padding: 0.65rem 1.1rem !important;
    }

    .stButton button[kind="primary"] {
        background: #2860CF !important;
        border: 1px solid #2860CF !important;
        color: white !important;
    }

    [data-testid="stMetric"] {
        background: white;
        border: 1px solid #E2E8F0;
        border-radius: 14px;
        padding: 20px;
    }

    [data-testid="stSidebar"]
    [data-testid="stMetric"] {
        background: #1D304D;
        border: 1px solid #334155;
    }

    [data-testid="stChatInput"] {
        border-radius: 16px !important;
    }

    .lm-brand {
        padding: 6px 0 20px 0;
        display: flex;
        align-items: center;
        gap: 12px;
    }

    .lm-brand-icon {
        background: #3979F5;
        color: white;
        border-radius: 12px;
        width: 42px;
        height: 42px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 21px;
        font-weight: 800;
    }

    .lm-brand-name {
        color: #FFFFFF;
        font-size: 20px;
        font-weight: 800;
        letter-spacing: -0.5px;
    }

    .lm-brand-sub {
        color: #91A4C3;
        font-size: 10px;
        letter-spacing: 0.7px;
    }

    .lm-hero {
        background: linear-gradient(
            115deg, #172F62, #2860CF
        );
        border-radius: 20px;
        padding: 36px;
        color: white;
        margin-bottom: 20px;
    }

    .lm-hero h1 {
        color: #FFFFFF !important;
        font-size: 34px !important;
    }

    .lm-hero p {
        color: #DCE8FF !important;
        font-size: 15px;
        line-height: 1.7;
    }

    .lm-section {
        font-size: 11px;
        color: #91A4C3;
        letter-spacing: 1.6px;
        font-weight: 700;
        margin: 16px 0 12px;
    }

    </style>
    """, unsafe_allow_html=True)


    # Premium V3 overrides the existing design layers.
    st.markdown('<style>\n:root {--lm-v3-ink:#13294b;--lm-v3-blue:#2563eb;}\n.stApp,[data-testid="stAppViewContainer"] {background:radial-gradient(ellipse at 95% 0%,#dfeaff 0,transparent 37%),radial-gradient(ellipse at 0% 65%,#e9e5fa 0,transparent 32%),#f3f6fc !important;}\n[data-testid="stHeader"] {background:transparent !important;}\n.block-container,[data-testid="stMainBlockContainer"] {max-width:1380px !important;padding-top:2rem !important;padding-bottom:3rem !important;}\n[data-testid="stSidebar"] {background:linear-gradient(165deg,#101d35,#182c50) !important;}\n.lm-brand-icon {background:linear-gradient(135deg,#60a5fa,#2563eb) !important;box-shadow:0 6px 18px #0003;}\n.lm-v3-top {display:flex;justify-content:space-between;align-items:center;gap:12px;margin:0 0 16px;}\n.lm-v3-top strong {font-size:clamp(1.4rem,3vw,2rem);color:#13294b;letter-spacing:-.04em;}\n.lm-v3-top small {display:block;font-size:.72rem;letter-spacing:.13em;color:#526784;font-weight:700;}\n.lm-v3-pill {background:#e4edff;color:#234c9d;padding:7px 12px;border-radius:30px;font-size:.76rem;font-weight:700;white-space:nowrap;}\n.lm-v3-hero {position:relative;overflow:hidden;display:grid;grid-template-columns:1.5fr 1fr;align-items:center;gap:18px;background:radial-gradient(circle at 90% 15%,#4779dc 0,transparent 45%),linear-gradient(115deg,#142b50,#245bc7);border-radius:24px;padding:30px 36px;box-shadow:0 14px 34px #20488a24;min-height:240px;}\n.lm-v3-hero .lm-v3-kicker {font-size:.72rem;letter-spacing:.15em;font-weight:800;color:#bad7ff;}\n.lm-v3-hero h1 {color:white !important;font-size:clamp(1.8rem,3.3vw,2.8rem) !important;line-height:1.15;margin:10px 0 !important;padding:0 !important;}\n.lm-v3-hero p {color:#e0ebff !important;line-height:1.6;max-width:530px;}\n.lm-v3-hero img {width:100%;max-height:230px;object-fit:contain;}\n.lm-v3-tags {display:flex;flex-wrap:wrap;gap:7px;margin-top:16px;}\n.lm-v3-tags span {font-size:.75rem;color:#fff;background:#ffffff1c;border:1px solid #ffffff30;border-radius:20px;padding:5px 10px;}\n.lm-v3-stat {background:#fff;border:1px solid #dfe7f4;border-radius:16px;padding:15px 18px;min-height:122px;box-shadow:0 5px 18px #213c7009;transition:transform .16s,box-shadow .16s;}\n.lm-v3-stat:hover {transform:translateY(-3px);box-shadow:0 9px 22px #213c7018;}\n.lm-v3-stat .lm-v3-icon,.lm-v3-icon {display:inline-flex;align-items:center;justify-content:center;width:38px;height:38px;border-radius:11px;font-size:20px;background:var(--tint,#e6efff);color:var(--accent,#2563eb);}\n.lm-v3-stat b {display:block;font-size:1.85rem;line-height:1.3;color:#13294b;margin-top:6px;}\n.lm-v3-stat small {color:#526784;font-weight:600;font-size:.81rem;}\n.lm-v3-activity {min-height:110px;display:flex;align-items:flex-start;gap:13px;}\n.lm-v3-activity h3 {margin:2px 0 5px!important;padding:0!important;font-size:1.08rem!important;}\n.lm-v3-activity p {color:#526784;font-size:.9rem;margin:0;line-height:1.5;}\n[data-testid="stVerticalBlockBorderWrapper"]:has(.lm-v3-activity) {background:white;border-radius:17px;transition:box-shadow .18s,transform .18s;}\n[data-testid="stVerticalBlockBorderWrapper"]:has(.lm-v3-activity):hover {box-shadow:0 10px 24px #213c7014;transform:translateY(-2px);}\n.lm-v3-note {background:#e7efff;border:1px solid #d2e0fb;border-radius:15px;padding:14px 18px;color:#25457d;font-size:.88rem;line-height:1.6;}\n.lm-v3-side {margin:12px 0;padding:13px;border:1px solid #ffffff20;background:#ffffff0b;border-radius:13px;color:#dbeafe;font-size:.8rem;line-height:1.65;}\n.lm-v3-side strong {color:#fff;display:block;}\n[data-testid="stChatInput"] {border-radius:14px!important;border-color:#cbd5e1!important;box-shadow:none!important;}\n[data-testid="stChatInput"]:focus-within {border-color:#2563eb!important;box-shadow:0 0 0 2px #2563eb20!important;}\n[data-testid="stChatInput"] [data-baseweb="textarea"], [data-testid="stChatInput"] [data-baseweb="base-input"] {border-color:transparent!important;box-shadow:none!important;}\n[data-testid="stChatInput"] textarea:focus {outline:none!important;box-shadow:none!important;}\n[data-testid="stChatInput"] button:not(:disabled) {background:#2563eb!important;color:white!important;}\n@media(max-width:700px){.lm-v3-hero{grid-template-columns:1fr;padding:24px;}.lm-v3-hero img{max-height:145px;}.lm-v3-top{align-items:flex-start;flex-direction:column;}.lm-v3-stat{min-height:105px;}.lm-v3-activity{min-height:0;}}\n@media(prefers-reduced-motion:reduce){.lm-v3-stat,[data-testid="stVerticalBlockBorderWrapper"]:has(.lm-v3-activity){transition:none!important;transform:none!important;}}\n</style>', unsafe_allow_html=True)


def navigate():

    with st.sidebar:

        st.markdown("""
        <div class="lm-brand">
            <div class="lm-brand-icon">L</div>
            <div>
                <div class="lm-brand-name">
                    LearnMate
                </div>
                <div class="lm-brand-sub">
                    SIJ LEARNING PLATFORM
                </div>
            </div>
        </div>

        <div class="lm-section">
            WORKSPACE
        </div>
        """, unsafe_allow_html=True)

        pages = [
            "Beranda",
            "Latihan Adaptif",
            "Chat dengan LearnMate",
            "Perpustakaan",
            "Progres Belajar",
            "Tentang Aplikasi"
        ]

        requested_page = st.session_state.pop(
            "lm_navigation_target",
            None
        )

        manual_select = (
            pages.index(requested_page)
            if requested_page in pages
            else None
        )

        page = option_menu(
            menu_title=None,

            options=pages,

            icons=[
                "grid-1x2",
                "journal-check",
                "chat-dots",
                "book",
                "bar-chart",
                "info-circle"
            ],

            default_index=0,
            manual_select=manual_select,

            styles={

                "container": {
                    "padding": "0!important",
                    "background-color": "#101D35",
                    "border-radius": "0px",
                    "border": "none"
                },

                "icon": {
                    "color": "#A5B5D0",
                    "font-size": "17px"
                },

                "nav-link": {
                    "font-size": "14px",
                    "text-align": "left",
                    "margin": "5px 0",
                    "padding": "13px 12px",
                    "color": "#D2DCEC",
                    "border-radius": "9px",
                    "--hover-color": "#1E3454"
                },

                "nav-link-selected": {
                    "background-color": "#2860CF",
                    "color": "#FFFFFF",
                    "font-weight": "600"
                }
            },

            key="learnmate_main_navigation"
        )

        st.markdown('<div class="lm-v3-side"><strong>Learning companion</strong>BM25 · Qwen3 lokal<br>Belajar berdasarkan buku</div>', unsafe_allow_html=True)
        st.divider()

    return page


def get_bank_data():

    path = Path("data/bank_soal.json")

    if not path.exists():
        return []

    with open(path, encoding="utf-8-sig") as file:
        return json.load(file)


def go_to(page):

    st.session_state.lm_navigation_target = page

    st.rerun()



def render_home():
    knowledge = load_knowledge()
    bank = get_bank_data()
    catalog = get_subject_catalog()
    books = len({item["sumber"] for item in knowledge})
    subjects = len({item["mapel"] for item in catalog})
    st.markdown('<div class="lm-v3-top"><div><small>SIJ LEARNING WORKSPACE</small><strong>SIJ LearnMate AI</strong></div><span class="lm-v3-pill">SD · SMP · SMA</span></div>', unsafe_allow_html=True)
    st.markdown('''<div class="lm-v3-hero"><div><div class="lm-v3-kicker">YOUR PERSONAL LEARNING ASSISTANT</div><h1>Belajar lebih cerdas.<br>Raih potensimu.</h1><p>Temukan jawaban dari buku, latih kemampuanmu, dan berkembang bersama LearnMate.</p><div class="lm-v3-tags"><span>Berbasis buku</span><span>Latihan adaptif</span><span>AI lokal</span></div></div><img alt="Ilustrasi robot belajar dan buku" src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCA0MjAgMjcwIj48ZGVmcz48bGluZWFyR3JhZGllbnQgaWQ9ImEiIHgyPSIxIiB5Mj0iMSI+PHN0b3Agc3RvcC1jb2xvcj0iI2Y0ZjlmZiIvPjxzdG9wIG9mZnNldD0iMSIgc3RvcC1jb2xvcj0iI2E4Y2FmZiIvPjwvbGluZWFyR3JhZGllbnQ+PC9kZWZzPjxjaXJjbGUgY3g9IjIyMCIgY3k9IjEzMCIgcj0iMTEyIiBmaWxsPSIjZmZmZmZmIiBvcGFjaXR5PSIuMDkiLz48Y2lyY2xlIGN4PSIyMjAiIGN5PSIxMzAiIHI9IjkwIiBmaWxsPSJub25lIiBzdHJva2U9IiNmZmZmZmYiIHN0cm9rZS1vcGFjaXR5PSIuMTgiIHN0cm9rZS1kYXNoYXJyYXk9IjUgOSIvPjxlbGxpcHNlIGN4PSIyMjAiIGN5PSIyNDEiIHJ4PSIxMzUiIHJ5PSIxMyIgZmlsbD0iIzEwMjc0ZSIgb3BhY2l0eT0iLjM1Ii8+PGcgdHJhbnNmb3JtPSJyb3RhdGUoLTcgMjE0IDIxNikiPjxyZWN0IHg9IjExMiIgeT0iMjAzIiB3aWR0aD0iMjEyIiBoZWlnaHQ9IjI1IiByeD0iNyIgZmlsbD0iIzdkZDNmYyIvPjxyZWN0IHg9IjEyNSIgeT0iMjA4IiB3aWR0aD0iMTkwIiBoZWlnaHQ9IjE1IiByeD0iMyIgZmlsbD0iI2UwZjJmZSIvPjwvZz48ZyB0cmFuc2Zvcm09InJvdGF0ZSg1IDIwNSAxOTQpIj48cmVjdCB4PSIxMzAiIHk9IjE4MCIgd2lkdGg9IjE3MCIgaGVpZ2h0PSIyMyIgcng9IjUiIGZpbGw9IiNmYmJmMjQiLz48cmVjdCB4PSIxNDAiIHk9IjE4NCIgd2lkdGg9IjE1MCIgaGVpZ2h0PSIxNSIgcng9IjMiIGZpbGw9IiNmZmY1ZDUiLz48L2c+PHJlY3QgeD0iMTY5IiB5PSIxNDUiIHdpZHRoPSIxMDMiIGhlaWdodD0iNDIiIHJ4PSIyMCIgZmlsbD0idXJsKCNhKSIvPjxyZWN0IHg9IjE4OSIgeT0iMTUzIiB3aWR0aD0iNjMiIGhlaWdodD0iMTciIHJ4PSI4IiBmaWxsPSIjMjU2M2ViIi8+PHBhdGggZD0iTTIyMCA0OFYyOSIgc3Ryb2tlPSIjZGJlYWZlIiBzdHJva2Utd2lkdGg9IjYiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIvPjxjaXJjbGUgY3g9IjIyMCIgY3k9IjI1IiByPSI5IiBmaWxsPSIjZmJiZjI0Ii8+PHJlY3QgeD0iMTMwIiB5PSI0NSIgd2lkdGg9IjE4MCIgaGVpZ2h0PSIxMTEiIHJ4PSIzMyIgZmlsbD0idXJsKCNhKSIvPjxyZWN0IHg9IjE0NSIgeT0iNTkiIHdpZHRoPSIxNTAiIGhlaWdodD0iODMiIHJ4PSIyMyIgZmlsbD0iIzEzMjk0YiIvPjxyZWN0IHg9IjE3MyIgeT0iODAiIHdpZHRoPSIyMCIgaGVpZ2h0PSIzMCIgcng9IjEwIiBmaWxsPSIjN2RkM2ZjIi8+PHJlY3QgeD0iMjQ3IiB5PSI4MCIgd2lkdGg9IjIwIiBoZWlnaHQ9IjMwIiByeD0iMTAiIGZpbGw9IiM3ZGQzZmMiLz48cGF0aCBkPSJNMjA0IDExNVEyMjAgMTMxIDIzNiAxMTUiIGZpbGw9Im5vbmUiIHN0cm9rZT0iIzdkZDNmYyIgc3Ryb2tlLXdpZHRoPSI1IiBzdHJva2UtbGluZWNhcD0icm91bmQiLz48cmVjdCB4PSIxMTYiIHk9IjgxIiB3aWR0aD0iMTUiIGhlaWdodD0iMzYiIHJ4PSI3IiBmaWxsPSIjYTVjNmZmIi8+PHJlY3QgeD0iMzEwIiB5PSI4MSIgd2lkdGg9IjE1IiBoZWlnaHQ9IjM2IiByeD0iNyIgZmlsbD0iI2E1YzZmZiIvPjxnIGZpbGw9Im5vbmUiIHN0cm9rZT0iI2RiZWFmZSIgc3Ryb2tlLXdpZHRoPSIzIiBzdHJva2UtbGluZWNhcD0icm91bmQiPjxwYXRoIGQ9Ik03MiA1MnYyMG0tMTAtMTBoMjBNMzUwIDM1djIwbS0xMC0xMGgyME0zNjIgMTUxdjIwbS0xMC0xMGgyME04MSAxNjB2MTRtLTctN2gxNCIvPjwvZz48Y2lyY2xlIGN4PSI5NSIgY3k9IjExMSIgcj0iNSIgZmlsbD0iI2E3ZjNkMCIvPjxjaXJjbGUgY3g9IjM0MCIgY3k9IjIwMCIgcj0iNSIgZmlsbD0iI2ZiYmYyNCIvPjwvc3ZnPg=="></div>''', unsafe_allow_html=True)
    a, b = st.columns(2)
    if a.button("Mulai Belajar", type="primary", key="home_start", use_container_width=True):
        go_to("Latihan Adaptif")
    if b.button("Tanya LearnMate", key="home_v3_chat", use_container_width=True):
        go_to("Chat dengan LearnMate")
    stats = [("📚", books, "Buku Pembelajaran", "#2563eb", "#e6efff"), ("✎", len(bank), "Bank Soal", "#0d9488", "#dcf7f1"), ("▦", subjects, "Mata Pelajaran", "#7c3aed", "#efe7ff"), ("↗", 3, "Level Adaptif", "#b45309", "#fff1d5")]
    for col, (icon, value, label, color, tint) in zip(st.columns(4), stats):
        col.markdown(f'<div class="lm-v3-stat" style="--accent:{color};--tint:{tint}"><span class="lm-v3-icon">{icon}</span><b>{value}</b><small>{label}</small></div>', unsafe_allow_html=True)
    st.subheader("Pilih aktivitas belajarmu")
    st.caption("Mulai dari materi yang ingin dipahami atau latihan yang ingin diselesaikan.")
    activities = [
        ("✎", "Latihan Adaptif", "Latihan soal sesuai performa jawabanmu.", "Mulai Latihan", "Latihan Adaptif", "#7c3aed", "#efe7ff"),
        ("✦", "Chat dengan LearnMate", "Cari penjelasan materi dan halaman sumber buku.", "Mulai Percakapan", "Chat dengan LearnMate", "#2563eb", "#e6efff"),
        ("▤", "Perpustakaan Digital", "Jelajahi koleksi buku pembelajaran.", "Lihat Perpustakaan", "Perpustakaan", "#0d9488", "#dcf7f1"),
        ("↗", "Progres Belajar", "Pantau hasil latihan dan perkembangan level.", "Lihat Progres", "Progres Belajar", "#b45309", "#fff1d5")]
    for start in range(0, len(activities), 2):
        for i, (col, item) in enumerate(zip(st.columns(2), activities[start:start+2])):
            icon, title, desc, button, destination, color, tint = item
            with col:
                with st.container(border=True):
                    st.markdown(f'<div class="lm-v3-activity"><span class="lm-v3-icon" style="--accent:{color};--tint:{tint}">{icon}</span><div><h3>{title}</h3><p>{desc}</p></div></div>', unsafe_allow_html=True)
                    if st.button(button, key=f"home_card_{start+i}", use_container_width=True):
                        go_to(destination)
    st.markdown('<div class="lm-v3-note"><strong>Belajar dari sumber yang dapat ditelusuri.</strong> LearnMate menggabungkan BM25, penjelasan AI lokal opsional, dan latihan adaptif. Periksa referensi buku ketika mempelajari konsep baru.</div>', unsafe_allow_html=True)


def render_library():

    st.title("Perpustakaan Digital")

    st.caption(
        "Koleksi sumber pembelajaran SIJ LearnMate AI"
    )

    catalog = get_subject_catalog()
    knowledge = load_knowledge()

    school = st.selectbox(
        "Jenjang pendidikan",
        ["Semua", "SD", "SMP", "SMA"]
    )

    filtered = [
        item for item in catalog
        if school == "Semua"
        or item["jenjang"] == school
    ]

    st.metric("Buku tersedia", len(filtered))

    columns = st.columns(3)

    for i, item in enumerate(filtered):

        count = sum(
            q["sumber"] == item["file"]
            for q in knowledge
        )

        with columns[i % 3]:

            with st.container(border=True):

                st.caption(item["jenjang"])

                st.subheader(item["mapel"])

                st.write(
                    f"Kelas {item['kelas_roman']}"
                )

                st.caption(
                    f"{count} potongan materi"
                )


def render_progress():

    st.title("Progres Belajar")

    s = st.session_state.get(
        "manual_adaptive", {}
    )

    if not s.get("total"):

        st.info(
            "Belum ada hasil latihan pada sesi ini. "
            "Mulai latihan untuk melihat progresmu."
        )

        return

    total = s.get("total", 0)
    correct = s.get("correct", 0)

    c1, c2, c3 = st.columns(3)

    c1.metric("Soal dijawab", total)
    c2.metric("Jawaban benar", correct)
    c3.metric(
        "Akurasi",
        f"{correct / total * 100:.1f}%"
    )

    st.write(
        "Mata pelajaran:",
        s.get("subject", "-")
    )

    history = s.get("level_history", [])

    if history:

        st.subheader("Perkembangan Level")

        st.line_chart(history)

    st.caption(
        "Progres ditampilkan berdasarkan sesi "
        "latihan saat ini."
    )


def render_about():

    st.title("Tentang SIJ LearnMate AI")

    st.write(
        "SIJ LearnMate AI merupakan prototipe "
        "asisten pembelajaran interaktif dan "
        "adaptif berbasis buku pembelajaran."
    )

    st.subheader("Teknologi Pengembangan")

    st.markdown("""
    - **Python:** pemrosesan sistem
    - **Streamlit:** antarmuka website
    - **Ollama dan Qwen3:** conversational AI
    - **BM25:** pencarian informasi
    - **RAG:** jawaban berbasis knowledge
    - **JSON dan Excel:** pengelolaan bank soal
    - **Adaptive Learning:** penyesuaian level
    """)

    st.divider()

    st.write(
        "**Universitas Airlangga - 2026**"
    )


def render_footer():

    st.divider()

    st.caption(
        "SIJ LearnMate AI | "
        "Universitas Airlangga 2026"
    )



# SIJ_DIRECT_BRANDING_V2

from pathlib import Path as _BrandPath
import base64 as _BrandBase64

_BRAND_ASSETS = (
    _BrandPath(__file__).resolve().parent / "assets"
)

def _brand_uri(name):

    path = _BRAND_ASSETS / name

    encoded = _BrandBase64.b64encode(
        path.read_bytes()
    ).decode("ascii")

    return "data:image/jpeg;base64," + encoded


def _brand_css():

    background = _brand_uri("logo_sij_bg.jpg")

    css = """
    <style>

    [data-testid="stAppViewContainer"] {
        background-image:
            linear-gradient(
                rgba(244,247,252,.90),
                rgba(244,247,252,.90)
            ),
            url("SIJ_BACKGROUND") !important;

        background-repeat: no-repeat !important;
        background-position: right center !important;
        background-size: cover !important;
        background-attachment: fixed !important;
    }

    [data-testid="stMain"] {
        background: transparent !important;
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(
            180deg, #101D35, #17365D
        ) !important;
    }

    .lm-brand-icon {
        display: none !important;
    }

    .lm-brand {
        padding-top: 4px !important;
        padding-bottom: 12px !important;
        justify-content: center !important;
        text-align: center !important;
    }

    .lm-sij-banner-v2 {
        display: flex;
        align-items: center;
        gap: 24px;
        background: #FFFFFF;
        padding: 20px 26px;
        border-radius: 20px;
        border: 1px solid #DCE7F4;
        box-shadow: 0 6px 22px rgba(20,43,80,.08);
        margin-bottom: 20px;
    }

    .lm-sij-banner-v2 img {
        width: 240px;
        max-width: 42%;
        height: auto;
        object-fit: contain;
    }

    .lm-sij-banner-title {
        font-size: 23px;
        color: #142B50;
        font-weight: 800;
    }

    .lm-sij-banner-subtitle {
        font-size: 13px;
        line-height: 1.6;
        color: #64748B;
        margin-top: 6px;
    }

    @media (max-width: 768px) {

        .lm-sij-banner-v2 {
            flex-direction: column;
            align-items: flex-start;
        }

        .lm-sij-banner-v2 img {
            max-width: 100%;
        }

    }

    </style>
    """

    css = css.replace(
        "SIJ_BACKGROUND",
        background
    )

    st.markdown(
        css,
        unsafe_allow_html=True
    )


def _brand_school_banner():

    logo = _BRAND_ASSETS / "logo_sij_full.jpg"

    with st.container(border=True):

        logo_col, text_col = st.columns([1, 2])

        with logo_col:

            st.image(
                str(logo),
                use_container_width=True
            )

        with text_col:

            st.markdown(
                "<div style='color:#2563EB;"
                "font-size:11px;"
                "letter-spacing:1.5px;"
                "font-weight:800;'>"
                "SIJ DIGITAL LEARNING PLATFORM"
                "</div>",
                unsafe_allow_html=True
            )

            st.markdown(
                "### Belajar Cerdas Bersama LearnMate"
            )

            st.write(
                "Asisten pembelajaran interaktif dan adaptif "
                "berbasis buku dan kecerdasan buatan lokal."
            )

            st.caption(
                "Sekolah Indonesia Jeddah | Arab Saudi"
            )


# Mempertahankan fungsi sebelumnya.

_brand_previous_navigate = navigate
_brand_previous_home = render_home
_brand_previous_about = render_about


def navigate():

    _brand_css()

    logo = _BRAND_ASSETS / "logo_sij_icon.jpg"

    with st.sidebar:

        left, center, right = st.columns([1, 2, 1])

        with center:

            st.image(
                str(logo),
                width=100
            )

    return _brand_previous_navigate()


def render_home():

    _brand_school_banner()
    _brand_previous_home()


def render_about():

    st.image(
        str(_BRAND_ASSETS / "logo_sij_full.jpg"),
        width=340
    )

    _brand_previous_about()



# LEARNMATE_PREMIUM_LIBRARY_V5

import hashlib as _lib_hash
import html as _lib_html
from pathlib import Path as _LibPath

_LIB_ROOT = _LibPath(__file__).resolve().parent
_LIB_COVERS = _LIB_ROOT / "assets" / "library_covers"

_LIB_COVERS.mkdir(parents=True, exist_ok=True)


def _lib_pdf(filename):

    try:
        from visual_retrieval import find_pdf

        result = find_pdf(filename)

        if result and _LibPath(result).is_file():
            return _LibPath(result)

    except Exception:
        pass

    root = _LIB_ROOT / "sources"

    for path in root.rglob("*.pdf"):

        if path.name.casefold() == str(filename).casefold():
            return path

    return None


def _lib_cover(filename):

    try:

        import pymupdf

        pdf = _lib_pdf(filename)

        if pdf is None:
            return None

        signature = (
            str(pdf.resolve())
            + str(pdf.stat().st_size)
            + str(pdf.stat().st_mtime_ns)
        )

        key = _lib_hash.sha256(
            signature.encode("utf-8")
        ).hexdigest()[:20]

        output = _LIB_COVERS / (key + ".png")

        if output.is_file() and output.stat().st_size > 0:
            return output

        with pymupdf.open(pdf) as document:

            if not len(document):
                return None

            page = document[0]

            pix = page.get_pixmap(
                matrix=pymupdf.Matrix(1, 1),
                alpha=False
            )

            pix.save(str(output))

        return output

    except Exception:
        return None


def _lib_style():

    css = """
<style>

/* PREMIUM DIGITAL LIBRARY */

[data-testid="stMain"] {
    background:
        radial-gradient(
            circle at 95% 0%,
            rgba(37,99,235,.11),
            transparent 32%
        ),
        radial-gradient(
            circle at 0% 80%,
            rgba(13,148,136,.07),
            transparent 30%
        ),
        #F1F5FB !important;
}

[data-testid="stMain"]::before {
    display: none !important;
}

[data-testid="stMainBlockContainer"],
[data-testid="stMain"] .block-container {
    max-width: 1320px !important;
    padding-top: 2rem !important;
}

.lm-lib-kicker {
    font-size: 11px;
    color: #64748B;
    letter-spacing: 1.6px;
    font-weight: 800;
    margin-bottom: 10px;
}

.lm-lib-hero {
    position: relative;
    overflow: hidden;
    background: linear-gradient(
        115deg,
        #142B50,
        #245CC9 65%,
        #0D9488
    );
    border-radius: 24px;
    padding: 30px 36px;
    color: white;
    box-shadow: 0 12px 30px rgba(20,43,80,.13);
    display: flex;
    align-items: center;
    gap: 24px;
}

.lm-lib-hero-copy {
    flex: 1;
    position: relative;
    z-index: 1;
}

.lm-lib-hero-label {
    color: #BFDBFE;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 1.6px;
}

.lm-lib-hero-title {
    font-size: clamp(25px, 3vw, 39px);
    line-height: 1.2;
    font-weight: 800;
    margin: 12px 0;
    color: #FFFFFF;
}

.lm-lib-hero-desc {
    color: #E0ECFF;
    font-size: 14px;
    line-height: 1.7;
}

.lm-lib-hero-art {
    width: 170px;
    flex-shrink: 0;
}

.lm-lib-hero-tag {
    display: inline-block;
    background: rgba(255,255,255,.14);
    border: 1px solid rgba(255,255,255,.18);
    border-radius: 30px;
    padding: 6px 12px;
    font-size: 11px;
    color: #FFFFFF;
    margin-top: 14px;
}

.lm-lib-stat {
    background: white;
    border: 1px solid #DFE7F3;
    padding: 18px;
    border-radius: 17px;
    box-shadow: 0 4px 18px rgba(20,43,80,.05);
    transition: transform .2s ease;
}

.lm-lib-stat:hover {
    transform: translateY(-3px);
}

.lm-lib-stat-icon {
    display: inline-flex;
    width: 36px;
    height: 36px;
    align-items: center;
    justify-content: center;
    border-radius: 10px;
    font-size: 19px;
}

.lm-lib-stat-number {
    font-size: 29px;
    font-weight: 800;
    color: #142B50;
    margin-top: 10px;
}

.lm-lib-stat-label {
    font-size: 12px;
    color: #64748B;
}

.lm-lib-school {
    display: inline-block;
    color: #255CB7;
    background: #EAF2FF;
    border-radius: 20px;
    padding: 4px 10px;
    font-size: 11px;
    font-weight: 700;
}

.lm-lib-book-title {
    color: #142B50;
    font-size: 18px;
    font-weight: 800;
    line-height: 1.35;
    margin-top: 9px;
}

.lm-lib-book-meta {
    font-size: 12px;
    color: #64748B;
    margin-top: 6px;
}

.lm-lib-cover {
    width: 100%;
    height: 255px;
    object-fit: contain;
    background: #EDF2F9;
    border-radius: 13px;
    box-shadow: 0 5px 15px rgba(20,43,80,.07);
}

[data-testid="stMain"] .stButton > button,
[data-testid="stMain"] .stDownloadButton > button {
    border-radius: 11px !important;
    font-weight: 600;
    border-color: #D7E4F5;
    transition: all .18s ease;
}

[data-testid="stMain"] .stButton > button:hover,
[data-testid="stMain"] .stDownloadButton > button:hover {
    border-color: #2563EB;
    color: #2563EB;
    box-shadow: 0 4px 12px rgba(37,99,235,.10);
}

[data-testid="stMain"] [data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: 18px !important;
    border-color: #DCE7F4 !important;
    background-color: #FFFFFF;
}

[data-testid="stTextInput"] input {
    border-radius: 11px !important;
}

[data-testid="stMain"] [data-baseweb="select"] > div {
    background: white;
    border-radius: 11px;
}

@media (max-width: 768px) {

    .lm-lib-hero {
        padding: 22px;
    }

    .lm-lib-hero-art {
        width: 90px;
    }

    .lm-lib-cover {
        height: 200px;
    }
}

@media (max-width: 480px) {

    .lm-lib-hero-art {
        display: none;
    }

}

@media (prefers-reduced-motion: reduce) {

    .lm-lib-stat,
    [data-testid="stMain"] button {
        transition: none !important;
        transform: none !important;
    }

}

</style>
"""

    st.markdown(css, unsafe_allow_html=True)


def _lib_hero():

    art = (
        '<svg viewBox="0 0 180 170" '
        'xmlns="http://www.w3.org/2000/svg">'
        '<circle cx="90" cy="80" r="73" '
        'fill="white" opacity=".07"/>'
        '<ellipse cx="90" cy="153" rx="70" ry="8" '
        'fill="#10213C" opacity=".25"/>'
        '<rect x="24" y="137" width="132" height="16" '
        'rx="4" fill="#93C5FD"/>'
        '<rect x="34" y="117" width="120" height="17" '
        'rx="4" fill="#FBBF24" '
        'transform="rotate(-5 90 125)"/>'
        '<rect x="22" y="98" width="132" height="17" '
        'rx="4" fill="#5EEAD4" '
        'transform="rotate(4 90 106)"/>'
        '<path d="M38 24 Q66 19 90 38 '
        'L90 96 Q66 78 38 82Z" fill="#FFFFFF"/>'
        '<path d="M90 38 Q113 19 142 24 '
        'L142 82 Q114 78 90 96Z" fill="#DCEAFF"/>'
        '<path d="M90 38 V96" stroke="#93C5FD" '
        'stroke-width="2"/>'
        '<path d="M48 40 L78 48 M48 51 L78 59 '
        'M48 62 L78 70 M101 48 L131 40 '
        'M101 59 L131 51 M101 70 L131 62" '
        'stroke="#A5BCE0" stroke-width="2" '
        'stroke-linecap="round"/>'
        '<path d="M16 32 v12 M10 38 h12 '
        'M156 49 v14 M149 56 h14" '
        'stroke="#C7E7FF" stroke-width="2" '
        'stroke-linecap="round"/>'
        '</svg>'
    )

    content = (
        '<div class="lm-lib-kicker">'
        'LEARNING WORKSPACE / DIGITAL LIBRARY'
        '</div>'
        '<div class="lm-lib-hero">'
        '<div class="lm-lib-hero-copy">'
        '<div class="lm-lib-hero-label">'
        'SIJ DIGITAL KNOWLEDGE CENTER'
        '</div>'
        '<div class="lm-lib-hero-title">'
        'Perpustakaan Digital'
        '</div>'
        '<div class="lm-lib-hero-desc">'
        'Jelajahi ilmu, temukan inspirasi, dan mulai '
        'petualangan belajarmu bersama koleksi buku '
        'Sekolah Indonesia Jeddah.'
        '</div>'
        '<span class="lm-lib-hero-tag">'
        'Koleksi pembelajaran SD - SMP - SMA'
        '</span></div>'
        '<div class="lm-lib-hero-art">'
        + art
        + '</div></div>'
    )

    st.markdown(content, unsafe_allow_html=True)


def _lib_stat(icon, number, label, color):

    value = f"{number:,}".replace(",", ".")

    content = (
        '<div class="lm-lib-stat">'
        '<div class="lm-lib-stat-icon" '
        'style="background:' + color + ';">'
        + icon + '</div>'
        '<div class="lm-lib-stat-number">'
        + value + '</div>'
        '<div class="lm-lib-stat-label">'
        + label + '</div></div>'
    )

    st.markdown(content, unsafe_allow_html=True)


def render_library():

    import base64

    _lib_style()
    _lib_hero()

    catalog = get_subject_catalog()
    knowledge = load_knowledge()

    counts = {}

    for item in knowledge:

        filename = item.get("sumber", "")

        counts[filename] = counts.get(filename, 0) + 1

    subjects = {
        item.get("mapel", "")
        for item in catalog
    }

    st.write("")

    a, b, c = st.columns(3)

    with a:
        _lib_stat(
            "&#128218;",
            len(catalog),
            "Koleksi Buku",
            "#E5EEFF"
        )

    with b:
        _lib_stat(
            "&#127891;",
            len(subjects),
            "Mata Pelajaran",
            "#EFE7FF"
        )

    with c:
        _lib_stat(
            "&#128196;",
            len(knowledge),
            "Potongan Materi",
            "#DDF8F1"
        )

    st.write("")

    # FILTER DAN PENCARIAN

    with st.container(border=True):

        search_col, school_col, subject_col = st.columns(
            [2, 1, 1]
        )

        with search_col:

            query = st.text_input(
                "Cari buku",
                placeholder="Judul atau mata pelajaran...",
                key="lib_v5_search"
            )

        with school_col:

            school = st.selectbox(
                "Jenjang",
                ["Semua", "SD", "SMP", "SMA"],
                key="lib_v5_school"
            )

        with subject_col:

            subject = st.selectbox(
                "Mata Pelajaran",
                ["Semua"] + sorted(subjects),
                key="lib_v5_subject"
            )

    filtered = []

    for item in catalog:

        if (
            school != "Semua"
            and item.get("jenjang") != school
        ):
            continue

        if (
            subject != "Semua"
            and item.get("mapel") != subject
        ):
            continue

        searchable = " ".join(
            str(item.get(field, ""))
            for field in [
                "file",
                "mapel",
                "judul_buku",
                "kelas_roman",
                "jenjang"
            ]
        ).casefold()

        if query.strip().casefold() not in searchable:
            continue

        filtered.append(item)

    st.subheader("Koleksi Pembelajaran")

    st.caption(
        f"Menampilkan {len(filtered)} dari "
        f"{len(catalog)} koleksi buku."
    )

    if not filtered:

        st.info(
            "Buku belum ditemukan. "
            "Coba gunakan kata kunci atau filter lainnya."
        )

        return

    # BOOK CARDS

    for start in range(0, len(filtered), 3):

        columns = st.columns(3)

        for index, item in enumerate(
            filtered[start:start + 3]
        ):

            filename = item["file"]
            mapel = str(item.get("mapel", "Buku"))
            kelas = str(item.get("kelas_roman", "-"))
            jenjang = str(item.get("jenjang", "-"))
            count = counts.get(filename, 0)

            unique_key = _lib_hash.sha256(
                filename.encode("utf-8")
            ).hexdigest()[:20]

            with columns[index]:

                with st.container(border=True):

                    cover = _lib_cover(filename)

                    if cover:

                        encoded = base64.b64encode(
                            cover.read_bytes()
                        ).decode("ascii")

                        st.markdown(
                            '<img class="lm-lib-cover" '
                            'alt="Sampul buku" '
                            'src="data:image/png;base64,'
                            + encoded + '">',
                            unsafe_allow_html=True
                        )

                    else:

                        st.markdown(
                            '<div class="lm-lib-cover" '
                            'style="display:flex;'
                            'align-items:center;'
                            'justify-content:center;'
                            'font-size:60px;">'
                            '&#128218;</div>',
                            unsafe_allow_html=True
                        )

                    title_html = (
                        '<span class="lm-lib-school">'
                        + _lib_html.escape(jenjang)
                        + '</span>'
                        '<div class="lm-lib-book-title">'
                        + _lib_html.escape(mapel)
                        + '</div>'
                        '<div class="lm-lib-book-meta">'
                        'Kelas '
                        + _lib_html.escape(kelas)
                        + ' | '
                        + str(count)
                        + ' potongan materi'
                        '</div>'
                    )

                    st.markdown(
                        title_html,
                        unsafe_allow_html=True
                    )

                    pdf = _lib_pdf(filename)

                    if pdf:

                        with st.expander("Buka Buku"):

                            try:

                                import pymupdf

                                with pymupdf.open(
                                    pdf
                                ) as document:

                                    total = len(document)

                                    if total:

                                        page = st.number_input(
                                            "Halaman PDF",
                                            min_value=1,
                                            max_value=total,
                                            value=1,
                                            step=1,
                                            key=(
                                                "lib_page_"
                                                + unique_key
                                            )
                                        )

                                        if st.button(
                                            "Tampilkan Halaman",
                                            key=(
                                                "lib_view_"
                                                + unique_key
                                            )
                                        ):

                                            pix = document[
                                                int(page) - 1
                                            ].get_pixmap()

                                            st.image(
                                                pix.tobytes("png"),
                                                use_container_width=True
                                            )

                                        st.caption(
                                            f"Total {total} "
                                            "halaman PDF"
                                        )

                                st.download_button(
                                    "Unduh PDF",
                                    data=pdf.read_bytes(),
                                    file_name=filename,
                                    mime="application/pdf",
                                    key=(
                                        "lib_download_"
                                        + unique_key
                                    ),
                                    use_container_width=True
                                )

                            except Exception:

                                st.warning(
                                    "Buku belum dapat dibuka."
                                )

                    else:

                        st.caption(
                            "PDF sumber belum ditemukan."
                        )

    st.write("")

    st.caption(
        "SIJ Digital Knowledge Center | "
        "Sekolah Indonesia Jeddah"
    )



# LEARNMATE_ANALYTICS_DASHBOARD_V7

import html as _analytics_html


def _analytics_style():

    css = """
<style>

/* LEARNING ANALYTICS V7 */

[data-testid="stMain"] {
    background:
        radial-gradient(
            circle at 95% 0%,
            rgba(245,158,11,.10),
            transparent 32%
        ),
        radial-gradient(
            circle at 0% 80%,
            rgba(37,99,235,.07),
            transparent 35%
        ),
        #F3F6FB !important;
}

[data-testid="stMain"]::before {
    display: none !important;
}

[data-testid="stMainBlockContainer"],
[data-testid="stMain"] .block-container {
    max-width: 1300px !important;
    padding-top: 2rem !important;
    padding-bottom: 3rem !important;
}

/* HERO */

.lm-analytics-kicker {
    font-size: 11px;
    color: #64748B;
    letter-spacing: 1.6px;
    font-weight: 800;
    margin-bottom: 10px;
}

.lm-analytics-hero {
    position: relative;
    overflow: hidden;

    display: flex;
    align-items: center;
    gap: 24px;

    background: linear-gradient(
        115deg,
        #142B50,
        #284D85 65%,
        #B77921
    );

    color: #FFFFFF;
    border-radius: 24px;
    padding: 28px 34px;

    box-shadow:
        0 12px 28px rgba(20,43,80,.15);
}

.lm-analytics-copy {
    flex: 1;
}

.lm-analytics-label {
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 1.6px;
    color: #FDE6B8;
}

.lm-analytics-title {
    font-size: clamp(25px,3vw,39px);
    line-height: 1.2;
    font-weight: 800;
    color: white;
    margin: 12px 0;
}

.lm-analytics-description {
    color: #E7EFFD;
    font-size: 14px;
    line-height: 1.7;
}

.lm-analytics-tag {
    display: inline-block;
    margin-top: 15px;

    padding: 6px 12px;
    border-radius: 30px;

    background: rgba(255,255,255,.13);
    border: 1px solid rgba(255,255,255,.16);

    color: white;
    font-size: 11px;
    font-weight: 600;
}

.lm-analytics-art {
    width: 165px;
    flex-shrink: 0;
}

/* METRIC CARDS */

.lm-analytics-card {
    background: white;
    padding: 19px;
    min-height: 135px;

    border-radius: 18px;
    border: 1px solid #DFE7F3;

    box-shadow:
        0 5px 20px rgba(20,43,80,.05);

    transition:
        transform .2s ease,
        box-shadow .2s ease;
}

.lm-analytics-card:hover {
    transform: translateY(-3px);
    box-shadow:
        0 8px 24px rgba(20,43,80,.10);
}

.lm-analytics-icon {
    display: inline-flex;

    width: 37px;
    height: 37px;

    align-items: center;
    justify-content: center;

    font-size: 20px;
    border-radius: 11px;
}

.lm-analytics-value {
    font-size: 29px;
    font-weight: 800;
    color: #142B50;
    margin-top: 10px;
    overflow-wrap: anywhere;
}

.lm-analytics-caption {
    font-size: 12px;
    color: #64748B;
    margin-top: 4px;
}

/* EMPTY STATE */

.lm-analytics-empty {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;

    background: #F4F7FC;
    border: 1px dashed #D4DDEA;

    min-height: 235px;
    padding: 22px;
    border-radius: 16px;

    text-align: center;
}

.lm-analytics-empty-icon {
    font-size: 42px;
    margin-bottom: 12px;
}

.lm-analytics-empty-title {
    color: #475569;
    font-weight: 700;
    font-size: 15px;
}

.lm-analytics-empty-detail {
    color: #64748B;
    font-size: 12px;
    margin-top: 7px;
}

/* ACHIEVEMENT */

.lm-achievement {
    background: white;
    border-radius: 18px;
    border: 1px solid #E1E7F1;

    padding: 20px;
    min-height: 155px;

    text-align: center;
    box-shadow:
        0 4px 15px rgba(20,43,80,.04);
}

.lm-achievement-icon {
    font-size: 32px;
    margin-bottom: 8px;
}

.lm-achievement-title {
    color: #142B50;
    font-weight: 800;
    font-size: 15px;
}

.lm-achievement-detail {
    color: #64748B;
    font-size: 12px;
    margin-top: 7px;
}

.lm-achievement-status {
    display: inline-block;
    border-radius: 20px;
    padding: 5px 11px;

    font-size: 10px;
    font-weight: 700;
    margin-top: 10px;
}

/* RECOMMENDATION */

.lm-learning-recommendation {
    background: #FFFBEB;
    border: 1px solid #F6E4AE;
    border-left: 4px solid #D97706;

    padding: 18px 22px;
    border-radius: 13px;

    color: #854D0E;
    line-height: 1.7;
    font-size: 14px;
}

/* CONTAINERS */

[data-testid="stMain"]
[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #FFFFFF;
    border-radius: 18px !important;
    border-color: #DFE7F2 !important;
}

/* BUTTONS */

[data-testid="stMain"] .stButton > button {
    border-radius: 12px !important;
    min-height: 45px;
    font-weight: 650 !important;
}

[data-testid="stMain"]
button[kind="primary"] {
    background: linear-gradient(
        115deg,#142B50,#2563EB
    ) !important;

    border: none !important;
    color: white !important;
}

[data-testid="stMain"]
.stButton > button:hover:not(:disabled) {

    border-color: #2563EB;
    box-shadow: 0 5px 15px rgba(37,99,235,.12);
}

/* RESPONSIVE */

@media (max-width: 768px) {

    .lm-analytics-hero {
        padding: 22px;
    }

    .lm-analytics-art {
        width: 90px;
    }

    .lm-analytics-card {
        padding: 12px;
        min-height: auto;
    }

    .lm-analytics-value {
        font-size: 23px;
    }

}

@media (max-width: 480px) {

    .lm-analytics-art {
        display: none;
    }

}

@media (prefers-reduced-motion: reduce) {

    .lm-analytics-card {
        transition: none !important;
        transform: none !important;
    }

}

</style>
"""

    st.markdown(css, unsafe_allow_html=True)


# ==========================================================
# HERO ILLUSTRATION
# ==========================================================

def _analytics_hero():

    art = (
        '<svg viewBox="0 0 180 170" '
        'xmlns="http://www.w3.org/2000/svg">'

        '<circle cx="90" cy="80" r="76" '
        'fill="#FFFFFF" opacity=".07"/>'

        '<ellipse cx="90" cy="150" rx="67" ry="8" '
        'fill="#142B50" opacity=".25"/>'

        '<rect x="20" y="22" width="140" '
        'height="124" rx="15" fill="#F8FAFC"/>'

        '<rect x="35" y="110" width="19" '
        'height="20" rx="4" fill="#BFDBFE"/>'

        '<rect x="65" y="88" width="19" '
        'height="42" rx="4" fill="#60A5FA"/>'

        '<rect x="95" y="66" width="19" '
        'height="64" rx="4" fill="#2563EB"/>'

        '<rect x="125" y="42" width="19" '
        'height="88" rx="4" fill="#F59E0B"/>'

        '<path d="M35 90 L73 69 L103 49 L141 32" '
        'stroke="#0D9488" stroke-width="3" '
        'stroke-linecap="round" fill="none"/>'

        '<circle cx="141" cy="32" '
        'r="5" fill="#0D9488"/>'

        '<path d="M12 14 v14 M5 21 h14 '
        'M163 100 v14 M156 107 h14" '
        'stroke="#FDE68A" stroke-width="2.5" '
        'stroke-linecap="round"/>'

        '</svg>'
    )

    content = (
        '<div class="lm-analytics-kicker">'
        'SIJ LEARNING WORKSPACE / LEARNING ANALYTICS'
        '</div>'

        '<div class="lm-analytics-hero">'
        '<div class="lm-analytics-copy">'

        '<div class="lm-analytics-label">'
        'YOUR LEARNING JOURNEY'
        '</div>'

        '<div class="lm-analytics-title">'
        'Progres Belajar'
        '</div>'

        '<div class="lm-analytics-description">'
        'Setiap langkah kecil adalah kemajuan. '
        'Kenali kemampuanmu, pantau hasil latihan, '
        'dan raih target pembelajaranmu.'
        '</div>'

        '<span class="lm-analytics-tag">'
        'Personalized Learning Analytics'
        '</span>'

        '</div>'

        '<div class="lm-analytics-art">'
        + art +
        '</div></div>'
    )

    st.markdown(content, unsafe_allow_html=True)


# ==========================================================
# STATISTIC CARDS
# ==========================================================

def _analytics_metric(icon, value, label, color):

    value = _analytics_html.escape(str(value))
    label = _analytics_html.escape(str(label))

    content = (
        '<div class="lm-analytics-card">'

        '<div class="lm-analytics-icon" '
        'style="background:' + color + ';">'
        + icon + '</div>'

        '<div class="lm-analytics-value">'
        + value + '</div>'

        '<div class="lm-analytics-caption">'
        + label + '</div></div>'
    )

    st.markdown(content, unsafe_allow_html=True)


# ==========================================================
# EMPTY CHART
# ==========================================================

def _analytics_empty(icon, title, detail):

    content = (
        '<div class="lm-analytics-empty">'

        '<div class="lm-analytics-empty-icon">'
        + icon + '</div>'

        '<div class="lm-analytics-empty-title">'
        + title + '</div>'

        '<div class="lm-analytics-empty-detail">'
        + detail + '</div></div>'
    )

    st.markdown(content, unsafe_allow_html=True)


# ==========================================================
# ACCURACY DONUT
# ==========================================================

def _analytics_donut(correct, total):

    if total > 0:
        accuracy = max(0, min(100, correct / total * 100))
        value = f"{accuracy:.1f}%"
        detail = "Akurasi jawaban"
    else:
        accuracy = 0
        value = "-"
        detail = "Belum tersedia"

    arc = accuracy * 2.8274

    svg = (
        '<svg viewBox="0 0 260 190" '
        'xmlns="http://www.w3.org/2000/svg" '
        'style="width:100%;max-height:235px;">'

        '<circle cx="130" cy="90" r="45" '
        'fill="none" stroke="#E7EDF5" '
        'stroke-width="16"/>'

        '<circle cx="130" cy="90" r="45" '
        'fill="none" stroke="#0D9488" '
        'stroke-width="16" '
        'stroke-linecap="round" '
        'stroke-dasharray="' + str(arc) + ' 282.74" '
        'transform="rotate(-90 130 90)" '
        'opacity="' + ("1" if total and correct else "0") + '"/>'

        '<text x="130" y="91" '
        'text-anchor="middle" '
        'font-size="27" font-weight="800" '
        'fill="#142B50">'
        + value + '</text>'

        '<text x="130" y="110" '
        'text-anchor="middle" '
        'font-size="10" fill="#64748B">'
        + detail + '</text>'

        '</svg>'
    )

    st.markdown(svg, unsafe_allow_html=True)


# ==========================================================
# ACHIEVEMENT CARD
# ==========================================================

def _analytics_achievement(icon, title, detail, achieved):

    if achieved:

        color = "#DCFCE7"
        text_color = "#15803D"
        status = "TERCAPAI"

    else:

        color = "#F1F5F9"
        text_color = "#64748B"
        status = "BELUM TERCAPAI"

    content = (
        '<div class="lm-achievement">'

        '<div class="lm-achievement-icon">'
        + icon + '</div>'

        '<div class="lm-achievement-title">'
        + title + '</div>'

        '<div class="lm-achievement-detail">'
        + detail + '</div>'

        '<span class="lm-achievement-status" '
        'style="background:' + color
        + ';color:' + text_color + ';">'
        + status + '</span></div>'
    )

    st.markdown(content, unsafe_allow_html=True)


# ==========================================================
# MAIN LEARNING ANALYTICS DASHBOARD
# ==========================================================

def render_progress():

    _analytics_style()
    _analytics_hero()

    # Menggunakan data latihan asli.
    # Tidak membuat data dummy.

    s = st.session_state.get("manual_adaptive", {})

    if not isinstance(s, dict):
        s = {}

    total = max(0, int(s.get("total", 0) or 0))

    correct = max(
        0,
        min(total, int(s.get("correct", 0) or 0))
    )

    wrong = total - correct

    accuracy = (
        correct / total * 100
        if total > 0 else None
    )

    history = []

    for value in s.get("level_history", []) or []:

        try:

            level_value = int(value)

            if level_value in (1, 2, 3):
                history.append(level_value)

        except (TypeError, ValueError):
            pass

    level_names = {
        1: "Mudah",
        2: "Sedang",
        3: "Sulit"
    }

    current_level = (
        history[-1]
        if history and total else None
    )

    level_text = level_names.get(
        current_level, "-"
    )

    accuracy_text = (
        f"{accuracy:.1f}%"
        if accuracy is not None else "-"
    )

    st.caption("Ringkasan aktivitas belajar pada sesi ini")

    # ======================================================
    # KPI CARDS
    # ======================================================

    c1, c2, c3, c4 = st.columns(4)

    with c1:

        _analytics_metric(
            "&#128203;",
            total,
            "Soal dijawab",
            "#E5EEFF"
        )

    with c2:

        _analytics_metric(
            "&#9989;",
            correct,
            "Jawaban benar",
            "#DCFCE7"
        )

    with c3:

        _analytics_metric(
            "&#127919;",
            accuracy_text,
            "Akurasi",
            "#EDE9FE"
        )

    with c4:

        _analytics_metric(
            "&#127942;",
            level_text,
            "Level terakhir tercatat",
            "#FEF3C7"
        )

    if total:

        st.caption(
            "Mata pelajaran: "
            + str(s.get("subject", "-"))
        )

    # ======================================================
    # CHARTS
    # ======================================================

    st.subheader("Analisis Performa Belajar")

    left, right = st.columns([1.4, 1])

    with left:

        with st.container(border=True):

            st.markdown(
                "**Perkembangan Level**"
            )

            st.caption(
                "Perubahan tingkat kesulitan "
                "selama latihan"
            )

            if history and total:

                import pandas as pd
                import altair as alt

                frame = pd.DataFrame({
                    "Urutan": list(
                        range(1, len(history) + 1)
                    ),
                    "Level": history
                })

                chart = (
                    alt.Chart(frame)
                    .mark_line(
                        point=True,
                        color="#2563EB",
                        strokeWidth=3
                    )
                    .encode(

                        x=alt.X(
                            "Urutan:Q",
                            title="Urutan level tercatat",
                            axis=alt.Axis(
                                tickMinStep=1
                            )
                        ),

                        y=alt.Y(
                            "Level:Q",
                            scale=alt.Scale(
                                domain=[1, 3]
                            ),
                            axis=alt.Axis(
                                values=[1, 2, 3],
                                labelExpr=(
                                    "datum.value == 1 ? "
                                    "'Mudah' : "
                                    "datum.value == 2 ? "
                                    "'Sedang' : 'Sulit'"
                                )
                            ),
                            title="Tingkat kesulitan"
                        ),

                        tooltip=[
                            "Urutan:Q",
                            "Level:Q"
                        ]
                    )
                    .properties(height=235)
                )

                st.altair_chart(
                    chart,
                    use_container_width=True
                )

            else:

                _analytics_empty(
                    "&#128200;",
                    "Belum ada grafik perkembangan",
                    "Grafik akan muncul setelah "
                    "kamu mengerjakan latihan."
                )

    with right:

        with st.container(border=True):

            st.markdown("**Akurasi Jawaban**")

            st.caption(
                "Perbandingan hasil latihan"
            )

            _analytics_donut(correct, total)

            a, b = st.columns(2)

            with a:
                st.caption(
                    f"Benar: {correct}"
                )

            with b:
                st.caption(
                    f"Salah: {wrong}"
                )

    # ======================================================
    # RECOMMENDATION
    # ======================================================

    st.subheader("Rekomendasi Belajar")

    if total == 0:

        message = (
            "Mulai perjalanan belajarmu dengan "
            "mengerjakan latihan pertama. "
            "LearnMate akan menampilkan perkembangan "
            "kemampuan berdasarkan jawabanmu."
        )

    elif accuracy >= 80:

        message = (
            "Performa sementara kamu sangat baik. "
            "Pertahankan konsistensi dan lanjutkan "
            "latihan untuk memperkuat pemahaman."
        )

    elif accuracy >= 60:

        message = (
            "Pemahamanmu mulai berkembang. "
            "Ulangi materi yang belum dikuasai "
            "dan pelajari pembahasan soal."
        )

    else:

        message = (
            "Fokus pada penguatan konsep dasar. "
            "Gunakan Chat dengan LearnMate untuk "
            "mempelajari materi sebelum berlatih lagi."
        )

    st.markdown(
        '<div class="lm-learning-recommendation">'
        + _analytics_html.escape(message)
        + '</div>',
        unsafe_allow_html=True
    )

    # ======================================================
    # ACHIEVEMENTS
    # ======================================================

    st.subheader("Target Pencapaian")

    st.caption(
        "Target berdasarkan aktivitas pada sesi ini"
    )

    a1, a2, a3 = st.columns(3)

    with a1:

        _analytics_achievement(
            "&#127937;",
            "Langkah Pertama",
            "Menjawab minimal satu soal",
            total > 0
        )

    with a2:

        _analytics_achievement(
            "&#127919;",
            "Target Akurasi 80%",
            "Minimal 5 soal terjawab",
            total >= 5
            and accuracy is not None
            and accuracy >= 80
        )

    with a3:

        _analytics_achievement(
            "&#127942;",
            "Level Tertinggi",
            "Mencapai level sulit",
            total > 0 and 3 in history
        )

    # ======================================================
    # QUICK ACTIONS
    # ======================================================

    st.write("")

    action1, action2 = st.columns(2)

    with action1:

        if st.button(
            "Mulai / Lanjutkan Latihan",
            type="primary",
            key="analytics_v7_quiz",
            use_container_width=True
        ):

            go_to("Latihan Adaptif")

    with action2:

        if st.button(
            "Pelajari Materi dengan AI",
            key="analytics_v7_chat",
            use_container_width=True
        ):

            go_to("Chat dengan LearnMate")

    st.caption(
        "Progres berdasarkan sesi latihan saat ini. "
        "Data tidak mewakili riwayat belajar jangka panjang."
    )


