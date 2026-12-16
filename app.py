
from learnmate_ui import (
    apply_design,
    navigate,
    render_home,
    render_library,
    render_progress,
    render_about,
    render_footer
)

from manual_quiz import render_manual_quiz
from knowledge_chat import ask_knowledge
from safety_engine import safe_knowledge_call
from interactive_chat import get_welcome
from subject_catalog import get_subject_catalog
from knowledge_retrieval import get_books

from chatbot import generate_response
import streamlit as st

from quiz_engine import (
    load_questions,
    get_topics,
    get_question,
    check_answer,
    calculate_score,
    calculate_accuracy
)

from adaptive import (
    process_performance,
    get_level_name,
    get_level_feedback
)

# KONFIGURASI WEBSITE

st.set_page_config(
    page_title="SIJ LearnMate AI",
    page_icon="📚",
    layout="wide"
)


# LEARNMATE_THEME_STAGE_8
from learnmate_theme import apply_theme
apply_theme()

# Sembunyikan menu pengembang Streamlit (Deploy, Record a screencast, dll.)
st.markdown("""
<style>
[data-testid="stMainMenu"],
[data-testid="stAppDeployButton"],
[data-testid="stToolbarActions"] {
    display: none !important;
}
</style>
""", unsafe_allow_html=True)


# DESAIN WEBSITE

st.markdown("""
<style>
.stApp {
    background-color: #F5F7FB;
    color: #1E293B;
}

[data-testid="stSidebar"] {
    background-color: #E8EEF8;
}

.stButton > button {
    border-radius: 10px;
    width: 100%;
    min-height: 45px;
}

[data-testid="stMetric"] {
    background-color: white;
    padding: 15px;
    border-radius: 12px;
    border: 1px solid #E2E8F0;
}
</style>
""", unsafe_allow_html=True)



# CHAT BUBBLE DESIGN

st.markdown("""
<style>

/* Baris percakapan */
[data-testid="stChatMessage"] {
    display: flex !important;
    background: transparent !important;
    width: 100% !important;
    padding: 4px 0 !important;
    margin: 0 !important;
    gap: 10px !important;
    align-items: flex-end !important;
    justify-content: flex-start !important;
}

/* Gelembung percakapan */
[data-testid="stChatMessageContent"] {
    flex: 0 1 auto !important;
    width: fit-content !important;
    max-width: 75% !important;
    min-width: 0 !important;
    margin: 0 !important;
    padding: 12px 16px !important;
    border-radius: 18px !important;
    overflow-wrap: anywhere !important;
    text-align: left !important;
    align-self: flex-start !important;
}

/* Hilangkan jarak internal berlebihan */
[data-testid="stChatMessageContent"] p {
    margin: 0 !important;
    padding: 0 !important;
    line-height: 1.6 !important;
}

[data-testid="stChatMessageContent"] [data-testid="stMarkdownContainer"] {
    width: fit-content !important;
    margin: 0 !important;
}

/* CHAT LEARNMATE - KIRI */
[data-testid="stChatMessage"]:has(
    [data-testid="stChatMessageAvatarAssistant"]
) {
    flex-direction: row !important;
    justify-content: flex-start !important;
}

[data-testid="stChatMessage"]:has(
    [data-testid="stChatMessageAvatarAssistant"]
) [data-testid="stChatMessageContent"] {
    margin-right: auto !important;
    margin-left: 0 !important;
    background: #FFFFFF !important;
    color: #1E293B !important;
    border: 1px solid #E2E8F0 !important;
    border-bottom-left-radius: 4px !important;
}

[data-testid="stChatMessage"]:has(
    [data-testid="stChatMessageAvatarAssistant"]
) [data-testid="stChatMessageContent"] p {
    color: #1E293B !important;
}

/* CHAT SISWA - KANAN */
[data-testid="stChatMessage"]:has(
    [data-testid="stChatMessageAvatarUser"]
) {
    flex-direction: row !important;
    justify-content: flex-end !important;
}

[data-testid="stChatMessage"]:has(
    [data-testid="stChatMessageAvatarUser"]
) [data-testid="stChatMessageContent"] {
    margin-left: auto !important;
    margin-right: 0 !important;
    background: #2563EB !important;
    color: #FFFFFF !important;
    border-bottom-right-radius: 4px !important;
}

[data-testid="stChatMessage"]:has(
    [data-testid="stChatMessageAvatarUser"]
) [data-testid="stChatMessageContent"] p {
    color: #FFFFFF !important;
}

/* Hilangkan avatar siswa */
[data-testid="stChatMessageAvatarUser"] {
    display: none !important;
}

/* Avatar LearnMate */
[data-testid="stChatMessageAvatarAssistant"] {
    background-color: #2563EB !important;
    border-radius: 50% !important;
    flex-shrink: 0 !important;
    width: 34px !important;
    height: 34px !important;
}

/* Perkecil jarak antar elemen chat */
[data-testid="stVerticalBlock"]:has(
    > [data-testid="stChatMessage"]
) {
    gap: 8px !important;
}

/* Kolom pesan */
[data-testid="stChatInput"] {
    border-radius: 24px !important;
}

</style>
""", unsafe_allow_html=True)

# MEMBACA DATASET

data = load_questions()
topics = get_topics(data)

if not topics:
    st.error("Dataset belum memiliki topik.")
    st.stop()

# PEMILIHAN MODE PEMBELAJARAN
apply_design()
mode = navigate()

if mode != "Beranda":
    st.title("📚 SIJ LearnMate AI")
    st.caption("Asisten Pembelajaran Interaktif dan Adaptif")

if mode == "Beranda":
    render_home()
    render_footer()
    st.stop()

if mode == "Perpustakaan":
    render_library()
    render_footer()
    st.stop()

if mode == "Progres Belajar":
    render_progress()
    render_footer()
    st.stop()

if mode == "Tentang Aplikasi":
    render_about()
    render_footer()
    st.stop()





def display_book_name(filename):

    from subject_catalog import identify_book

    info = identify_book(
        filename,
        filename
    )

    if info:

        return (
            f"{info['mapel']} "
            f"Kelas {info['kelas_roman']}"
        )

    from knowledge_retrieval import load_knowledge

    for item in load_knowledge():

        if item["sumber"] == filename:

            return item["judul_buku"]

    from pathlib import Path

    return Path(filename).stem.replace("_", " ")



# MODE PERCAKAPAN AI

if mode == "Chat dengan LearnMate":
    # LEARNMATE_CHAT_WORKSPACE_V4
    st.markdown('\n<style>\n\n/* CHAT WORKSPACE V4 */\n\n[data-testid="stMain"] {\n    background:\n        radial-gradient(\n            circle at 95% 2%,\n            rgba(37,99,235,.11),\n            transparent 35%\n        ),\n        radial-gradient(\n            circle at 0% 65%,\n            rgba(20,184,166,.07),\n            transparent 30%\n        ),\n        #F1F5FB !important;\n}\n\n[data-testid="stMain"]::before {\n    display: none !important;\n}\n\n[data-testid="stMainBlockContainer"],\n[data-testid="stMain"] .block-container {\n    max-width: 1250px !important;\n    padding-top: 2rem !important;\n    padding-bottom: 2rem !important;\n}\n\n.lm-chat-kicker {\n    font-size: 11px;\n    letter-spacing: 1.7px;\n    color: #64748B;\n    font-weight: 700;\n    margin-bottom: 8px;\n}\n\n.lm-chat-hero-v4 {\n    position: relative;\n    overflow: hidden;\n    display: flex;\n    justify-content: space-between;\n    align-items: center;\n    gap: 24px;\n    background: linear-gradient(\n        115deg,\n        #142B50 0%,\n        #245DC9 65%,\n        #0D9488 100%\n    );\n    color: white;\n    border-radius: 24px;\n    padding: 30px 36px;\n    margin: 6px 0 20px;\n    box-shadow: 0 12px 28px rgba(20,43,80,.15);\n}\n\n.lm-chat-hero-v4::after {\n    content: "";\n    position: absolute;\n    width: 280px;\n    height: 280px;\n    right: -40px;\n    top: -80px;\n    border: 1px solid rgba(255,255,255,.16);\n    background: rgba(255,255,255,.035);\n    border-radius: 50%;\n    pointer-events: none;\n}\n\n.lm-chat-hero-copy {\n    position: relative;\n    z-index: 1;\n    flex: 1;\n}\n\n.lm-chat-hero-label {\n    font-size: 10px;\n    font-weight: 800;\n    letter-spacing: 1.8px;\n    color: #BFDBFE;\n}\n\n.lm-chat-hero-heading {\n    font-size: clamp(24px,3vw,38px);\n    font-weight: 800;\n    letter-spacing: -1px;\n    line-height: 1.25;\n    margin: 12px 0;\n    color: #FFFFFF;\n}\n\n.lm-chat-hero-desc {\n    color: #E0ECFF;\n    font-size: 14px;\n    line-height: 1.7;\n}\n\n.lm-chat-tags {\n    display: flex;\n    gap: 8px;\n    flex-wrap: wrap;\n    margin-top: 18px;\n}\n\n.lm-chat-tag {\n    padding: 6px 12px;\n    background: rgba(255,255,255,.13);\n    border: 1px solid rgba(255,255,255,.17);\n    border-radius: 30px;\n    color: #FFFFFF;\n    font-size: 11px;\n    font-weight: 600;\n}\n\n.lm-chat-robot {\n    position: relative;\n    z-index: 1;\n    width: 155px;\n    flex-shrink: 0;\n    filter: drop-shadow(\n        0 8px 14px rgba(0,0,0,.15)\n    );\n}\n\n.lm-chat-info {\n    background: white;\n    border: 1px solid #DFE7F3;\n    border-radius: 17px;\n    padding: 17px;\n    min-height: 117px;\n    box-shadow: 0 4px 18px rgba(20,43,80,.05);\n    transition: transform .18s ease,\n                box-shadow .18s ease;\n}\n\n.lm-chat-info:hover {\n    transform: translateY(-3px);\n    box-shadow: 0 8px 20px rgba(20,43,80,.1);\n}\n\n.lm-chat-info-icon {\n    display: inline-flex;\n    justify-content: center;\n    align-items: center;\n    width: 36px;\n    height: 36px;\n    font-size: 20px;\n    border-radius: 11px;\n    margin-bottom: 10px;\n}\n\n.lm-chat-info-label {\n    color: #64748B;\n    font-size: 11px;\n    margin-bottom: 4px;\n}\n\n.lm-chat-info-value {\n    color: #142B50;\n    font-weight: 800;\n    font-size: 14px;\n    overflow-wrap: anywhere;\n}\n\n.lm-chat-section-title {\n    color: #142B50;\n    font-weight: 750;\n    font-size: 16px;\n    margin: 18px 0 8px;\n}\n\n.lm-chat-tip {\n    border-left: 3px solid #14B8A6;\n    background: #EAF8F5;\n    color: #246B64;\n    padding: 11px 15px;\n    border-radius: 0 9px 9px 0;\n    font-size: 12px;\n    margin: 8px 0 15px;\n}\n\n/* CHAT BUBBLES */\n\n[data-testid="stChatMessage"] {\n    background: transparent !important;\n    border: none !important;\n    box-shadow: none !important;\n    padding: 7px 0 !important;\n    margin-bottom: 6px !important;\n}\n\n[data-testid="stChatMessageContent"] {\n    max-width: 85% !important;\n    padding: 15px 19px !important;\n    border-radius: 19px !important;\n    line-height: 1.7 !important;\n}\n\n[data-testid="stChatMessage"]:has(\n    [data-testid="stChatMessageAvatarAssistant"]\n) [data-testid="stChatMessageContent"] {\n    background: #FFFFFF !important;\n    border: 1px solid #DFE7F2 !important;\n    box-shadow: 0 3px 14px rgba(20,43,80,.045) !important;\n    border-bottom-left-radius: 5px !important;\n}\n\n[data-testid="stChatMessage"]:has(\n    [data-testid="stChatMessageAvatarUser"]\n) [data-testid="stChatMessageContent"] {\n    background: linear-gradient(\n        125deg,#245DCD,#2563EB\n    ) !important;\n    color: #FFFFFF !important;\n    border-bottom-right-radius: 5px !important;\n}\n\n[data-testid="stChatMessageAvatarAssistant"] {\n    background: linear-gradient(\n        135deg,#2563EB,#0D9488\n    ) !important;\n    border-radius: 13px !important;\n    width: 38px !important;\n    height: 38px !important;\n}\n\n/* BUTTONS */\n\n[data-testid="stMain"] .stButton > button {\n    border: 1px solid #D9E5F6;\n    border-radius: 12px !important;\n    background-color: #FFFFFF;\n    color: #2457B2;\n    font-weight: 600;\n    min-height: 44px;\n    transition: all .18s ease;\n}\n\n[data-testid="stMain"] .stButton > button:hover:not(:disabled) {\n    background: #EAF2FF;\n    border-color: #2563EB;\n    box-shadow: 0 4px 12px rgba(37,99,235,.09);\n}\n\n/* CHAT INPUT */\n\n[data-testid="stChatInput"] {\n    background: white !important;\n    border: 1px solid #BFD3EF !important;\n    border-radius: 18px !important;\n    box-shadow: 0 6px 24px rgba(20,43,80,.09) !important;\n    padding: 5px !important;\n}\n\n[data-testid="stChatInput"]:focus-within {\n    border-color: #2563EB !important;\n    box-shadow: 0 0 0 3px rgba(37,99,235,.10) !important;\n}\n\n[data-testid="stChatInput"] [data-baseweb] {\n    border-color: transparent !important;\n    box-shadow: none !important;\n    background: transparent !important;\n}\n\n[data-testid="stChatInput"] textarea {\n    background: transparent !important;\n    border: none !important;\n    outline: none !important;\n    box-shadow: none !important;\n    color: #142B50 !important;\n}\n\n[data-testid="stChatInput"] textarea:focus {\n    outline: none !important;\n    box-shadow: none !important;\n}\n\n[data-testid="stChatInput"] button:not(:disabled) {\n    color: white !important;\n    background: #2563EB !important;\n    border-radius: 10px !important;\n}\n\n[data-testid="stChatInput"] button:disabled {\n    background: #EDF2F7 !important;\n    color: #94A3B8 !important;\n}\n\n[data-testid="stBottomBlockContainer"] {\n    background: #F1F5FB !important;\n}\n\n/* RESPONSIVE */\n\n@media (max-width: 768px) {\n\n    .lm-chat-hero-v4 {\n        padding: 23px;\n    }\n\n    .lm-chat-robot {\n        width: 85px;\n    }\n\n    .lm-chat-info {\n        min-height: auto;\n    }\n\n    [data-testid="stChatMessageContent"] {\n        max-width: 93% !important;\n    }\n}\n\n@media (max-width: 480px) {\n\n    .lm-chat-robot {\n        display: none;\n    }\n}\n\n@media (prefers-reduced-motion: reduce) {\n\n    .lm-chat-info,\n    [data-testid="stMain"] .stButton > button {\n        transition: none !important;\n        transform: none !important;\n    }\n\n}\n\n</style>\n', unsafe_allow_html=True)
    st.markdown('<div class="lm-chat-kicker">LEARNING WORKSPACE / AI CHAT</div><div class="lm-chat-hero-v4"><div class="lm-chat-hero-copy"><div class="lm-chat-hero-label">YOUR PERSONAL AI LEARNING COMPANION</div><div class="lm-chat-hero-heading">Halo, siap belajar hari ini?</div><div class="lm-chat-hero-desc">Temukan jawaban, pahami materi, dan belajar lebih percaya diri bersama LearnMate.</div><div class="lm-chat-tags"><span class="lm-chat-tag">Berbasis Buku</span><span class="lm-chat-tag">AI Lokal</span><span class="lm-chat-tag">SD - SMP - SMA</span></div></div><div class="lm-chat-robot"><svg viewBox="0 0 180 170"     xmlns="http://www.w3.org/2000/svg">  <circle cx="90" cy="76" r="73"          fill="#FFFFFF" opacity=".06"/>  <ellipse cx="90" cy="151" rx="64" ry="8"           fill="#10213C" opacity=".24"/>  <path d="M90 39 V17"        stroke="#E0F2FE" stroke-width="4"        stroke-linecap="round"/>  <circle cx="90" cy="13" r="7" fill="#FBBF24"/>  <rect x="55" y="106" width="70" height="29"        rx="14" fill="#BFDBFE"/>  <rect x="27" y="36" width="126" height="86"        rx="29" fill="#EFF6FF"/>  <rect x="39" y="48" width="102" height="63"        rx="20" fill="#142B50"/>  <rect x="54" y="65" width="15" height="23"        rx="7" fill="#67E8F9"/>  <rect x="111" y="65" width="15" height="23"        rx="7" fill="#67E8F9"/>  <path d="M79 91 Q90 104 101 91"        stroke="#67E8F9"        stroke-width="3.5"        stroke-linecap="round"        fill="none"/>  <rect x="17" y="65" width="10" height="24"        rx="5" fill="#93C5FD"/>  <rect x="153" y="65" width="10" height="24"        rx="5" fill="#93C5FD"/>  <rect x="39" y="134" width="105" height="13"        rx="4" fill="#FBBF24"        transform="rotate(-5 90 140)"/>  <rect x="28" y="146" width="127" height="13"        rx="4" fill="#67E8F9"/>  <path d="M15 26 v14 M8 33 h14"        stroke="#C7E4FF" stroke-width="2"        stroke-linecap="round"/>  <path d="M161 22 v14 M154 29 h14"        stroke="#FDE68A" stroke-width="2"        stroke-linecap="round"/></svg></div></div>', unsafe_allow_html=True)



    books = get_books()

    if not books:
        st.error("Knowledge base belum tersedia.")
        st.stop()

    selected_book = st.sidebar.selectbox(
        "Pilih buku pembelajaran",
        books,
        index=books.index("informatika kelas 8.pdf") if "informatika kelas 8.pdf" in books else 0,
        format_func=display_book_name,
        key="selected_knowledge_book"
    )
    import html as _lm_html

    _lm_active_book = display_book_name(selected_book)

    def _lm_chat_info(icon, label, value, background):

        safe_value = _lm_html.escape(str(value))

        content = (
            '<div class="lm-chat-info">'
            '<div class="lm-chat-info-icon" style="background:'
            + background + ';">' + icon + '</div>'
            '<div class="lm-chat-info-label">' + label + '</div>'
            '<div class="lm-chat-info-value">' + safe_value + '</div>'
            '</div>'
        )

        st.markdown(content, unsafe_allow_html=True)


    _lm_a, _lm_b, _lm_c = st.columns(3)

    with _lm_a:

        _lm_chat_info(
            "&#128218;",
            "Buku Aktif",
            _lm_active_book,
            "#E5EEFF"
        )

    with _lm_b:

        _lm_ai_auto = st.session_state.get("lm_ai_auto", False)

        _lm_chat_info(
            "&#9889;",
            "Mode Belajar",
            "Buku + Penjelasan AI" if _lm_ai_auto else "Cepat (kutipan buku)",
            "#DDF8F3"
        )

        st.toggle(
            "Penjelasan AI otomatis",
            key="lm_ai_auto",
            help="Aktif: setiap pertanyaan materi langsung dijelaskan Qwen3 "
                 "(lebih lambat). Mati: tampil kutipan buku dulu, lalu "
                 "kamu bisa menekan 'Jelaskan dengan AI'."
        )

    with _lm_c:

        _lm_chat_info(
            "&#129302;",
            "Model AI",
            "Qwen3 1.7B",
            "#F0E7FF"
        )


    from conversation_manager import find_anchor
    from intent_engine import detect_intent

    info = next((x for x in get_subject_catalog() if x["file"] == selected_book), {})
    welcome = get_welcome(info.get("jenjang", ""), info.get("kelas_roman", ""), info.get("mapel", ""))
    if st.session_state.get("knowledge_book") != selected_book or "ai_messages" not in st.session_state:
        st.session_state.knowledge_book = selected_book
        st.session_state.ai_messages = [{"role": "assistant", "content": welcome}]

    # Nyalakan Ollama otomatis (sekali per jalannya aplikasi),
    # lalu muat Qwen3 ke memori di latar belakang.
    @st.cache_resource(show_spinner="Menyiapkan AI LearnMate...")
    def _lm_start_ai():
        import threading
        from knowledge_chat import (
            ensure_ollama_running, model_is_available, warm_up_model, MODEL
        )
        ok, message = ensure_ollama_running()
        if ok and not model_is_available():
            ok, message = False, (
                f"Model {MODEL} belum diunduh. Jalankan sekali di CMD: "
                f"ollama pull {MODEL}"
            )
        if ok:
            threading.Thread(target=warm_up_model, daemon=True).start()
        return ok, message

    _lm_ai_ok, _lm_ai_message = _lm_start_ai()
    if not _lm_ai_ok:
        _lm_start_ai.clear()  # coba lagi saat halaman dimuat ulang
        st.warning("Penjelasan AI belum tersedia: " + _lm_ai_message)

    left, right = st.columns([3, 1])
    left.caption(
        "Mode cepat: kutipan langsung dari buku. "
        "Penjelasan AI: Qwen3 menjelaskan materi buku dengan bahasanya sendiri (lebih lambat)."
    )
    if right.button("Chat baru", key="learnmate_simple_reset"):
        st.session_state.ai_messages = [{"role": "assistant", "content": welcome}]
        st.rerun()

    ai_commands = {"mode penjelasan ai", "penjelasan ai", "jelaskan dengan ai", "mode ai", "aktifkan ai"}
    fast_commands = {"mode cepat", "mode cepat bm25", "mode bm25", "aktifkan mode cepat"}

    def command_text(value):
        return " ".join(str(value).lower().strip(" .!? ").split())

    # Exclude old mode commands from the conversation context.
    history = [m for m in st.session_state.ai_messages
               if not (m.get("role") == "user" and command_text(m.get("content", "")) in ai_commands | fast_commands)]

    from visual_chat import render_visual_sources

    _lm_quick_prompt = None

    if len(st.session_state.ai_messages) <= 1:

        st.markdown(
            '<div class="lm-chat-section-title">'
            'Mulai dengan pertanyaan'
            '</div>',
            unsafe_allow_html=True
        )

        _lm_subject = str(info.get("mapel", "")).lower()
        _lm_class = str(info.get("kelas_roman", "")).upper()

        if "informatika" in _lm_subject and _lm_class == "VIII":

            _lm_questions = [
                "Apa itu data mentah?",
                "Apa fungsi sort?",
                "Apa fungsi filter?",
                "Bagaimana cara mengolah data?"
            ]

        else:

            _lm_questions = []

            try:
                from knowledge_retrieval import load_knowledge

                _lm_pages = [
                    item for item in load_knowledge()
                    if item.get("sumber") == selected_book
                ]

                _lm_headings = []

                for _lm_item in _lm_pages:

                    _lm_topic = str(
                        _lm_item.get("topik")
                        or _lm_item.get("subbab")
                        or _lm_item.get("bab")
                        or ""
                    ).strip()

                    if (
                        3 <= len(_lm_topic) <= 65
                        and _lm_topic not in _lm_headings
                        and not _lm_topic.isdigit()
                    ):
                        _lm_headings.append(_lm_topic)

                _lm_questions = [
                    "Jelaskan materi " + topic
                    for topic in _lm_headings[:4]
                ]

            except Exception:
                pass

        if _lm_questions:

            for _lm_start in range(0, len(_lm_questions), 2):

                _lm_cols = st.columns(2)

                for _lm_i, _lm_question in enumerate(
                    _lm_questions[_lm_start:_lm_start+2]
                ):

                    with _lm_cols[_lm_i]:

                        if st.button(
                            _lm_question,
                            key=f"lm_v4_question_{_lm_start+_lm_i}",
                            use_container_width=True
                        ):

                            _lm_quick_prompt = _lm_question

        else:

            st.caption(
                "Ketik topik yang ingin kamu pelajari "
                "berdasarkan buku pilihanmu."
            )

        st.markdown(
            '<div class="lm-chat-tip">'
            'Tips: Ajukan pertanyaan yang spesifik agar '
            'LearnMate dapat menemukan materi dan halaman '
            'buku yang paling sesuai.'
            '</div>',
            unsafe_allow_html=True
        )

    for index, message in enumerate(st.session_state.ai_messages):
        with st.chat_message(message["role"]):
            st.markdown(message.get("display", message["content"]))

            if message["role"] == "assistant":
                render_visual_sources(
                    message["content"],
                    selected_book,
                    index
                )

    # The action is available only for the most recent grounded material response.
    anchor = find_anchor(history)
    last = st.session_state.ai_messages[-1]
    last_user = next((m for m in reversed(history) if m.get("role") == "user"), {})
    last_query = str(last_user.get("content", ""))
    ai_clicked = False
    if anchor and last.get("role") == "assistant" and last.get("offer_ai", False):
        ai_clicked = st.button("Jelaskan dengan AI", key="learnmate_explain_ai", help="Penjelasan tambahan menggunakan Qwen3; materi buku tetap tersedia.")

    # LEARNMATE_CHAT_INPUT_UI_FIX_V2
    st.markdown('\n<style>\n\n/* LEARNMATE CHAT INPUT DESIGN */\n\n[data-testid="stChatInput"] {\n    border: 1px solid #CBD5E1 !important;\n    border-radius: 12px !important;\n    background-color: #FFFFFF !important;\n    box-shadow: none !important;\n}\n\n[data-testid="stChatInput"] > div {\n    border: none !important;\n    box-shadow: none !important;\n}\n\n[data-testid="stChatInput"] div[data-baseweb] {\n    border-color: transparent !important;\n    box-shadow: none !important;\n}\n\n[data-testid="stChatInput"] textarea {\n    border: none !important;\n    outline: none !important;\n    box-shadow: none !important;\n    background-color: transparent !important;\n    color: #1E293B !important;\n}\n\n[data-testid="stChatInput"] textarea:focus {\n    border: none !important;\n    outline: none !important;\n    box-shadow: none !important;\n}\n\n[data-testid="stChatInput"]:focus-within {\n    border: 1px solid #2563EB !important;\n    box-shadow: 0 0 0 2px rgba(37,99,235,0.10) !important;\n}\n\n[data-testid="stChatInput"] button:not(:disabled) {\n    background-color: #2563EB !important;\n    color: white !important;\n    border-radius: 8px !important;\n    border: none !important;\n}\n\n[data-testid="stChatInput"] button:disabled {\n    background-color: #F1F5F9 !important;\n    color: #94A3B8 !important;\n}\n\n</style>\n', unsafe_allow_html=True)

    st.markdown('\n<style>\n\n/* CHAT WORKSPACE V4 */\n\n[data-testid="stMain"] {\n    background:\n        radial-gradient(\n            circle at 95% 2%,\n            rgba(37,99,235,.11),\n            transparent 35%\n        ),\n        radial-gradient(\n            circle at 0% 65%,\n            rgba(20,184,166,.07),\n            transparent 30%\n        ),\n        #F1F5FB !important;\n}\n\n[data-testid="stMain"]::before {\n    display: none !important;\n}\n\n[data-testid="stMainBlockContainer"],\n[data-testid="stMain"] .block-container {\n    max-width: 1250px !important;\n    padding-top: 2rem !important;\n    padding-bottom: 2rem !important;\n}\n\n.lm-chat-kicker {\n    font-size: 11px;\n    letter-spacing: 1.7px;\n    color: #64748B;\n    font-weight: 700;\n    margin-bottom: 8px;\n}\n\n.lm-chat-hero-v4 {\n    position: relative;\n    overflow: hidden;\n    display: flex;\n    justify-content: space-between;\n    align-items: center;\n    gap: 24px;\n    background: linear-gradient(\n        115deg,\n        #142B50 0%,\n        #245DC9 65%,\n        #0D9488 100%\n    );\n    color: white;\n    border-radius: 24px;\n    padding: 30px 36px;\n    margin: 6px 0 20px;\n    box-shadow: 0 12px 28px rgba(20,43,80,.15);\n}\n\n.lm-chat-hero-v4::after {\n    content: "";\n    position: absolute;\n    width: 280px;\n    height: 280px;\n    right: -40px;\n    top: -80px;\n    border: 1px solid rgba(255,255,255,.16);\n    background: rgba(255,255,255,.035);\n    border-radius: 50%;\n    pointer-events: none;\n}\n\n.lm-chat-hero-copy {\n    position: relative;\n    z-index: 1;\n    flex: 1;\n}\n\n.lm-chat-hero-label {\n    font-size: 10px;\n    font-weight: 800;\n    letter-spacing: 1.8px;\n    color: #BFDBFE;\n}\n\n.lm-chat-hero-heading {\n    font-size: clamp(24px,3vw,38px);\n    font-weight: 800;\n    letter-spacing: -1px;\n    line-height: 1.25;\n    margin: 12px 0;\n    color: #FFFFFF;\n}\n\n.lm-chat-hero-desc {\n    color: #E0ECFF;\n    font-size: 14px;\n    line-height: 1.7;\n}\n\n.lm-chat-tags {\n    display: flex;\n    gap: 8px;\n    flex-wrap: wrap;\n    margin-top: 18px;\n}\n\n.lm-chat-tag {\n    padding: 6px 12px;\n    background: rgba(255,255,255,.13);\n    border: 1px solid rgba(255,255,255,.17);\n    border-radius: 30px;\n    color: #FFFFFF;\n    font-size: 11px;\n    font-weight: 600;\n}\n\n.lm-chat-robot {\n    position: relative;\n    z-index: 1;\n    width: 155px;\n    flex-shrink: 0;\n    filter: drop-shadow(\n        0 8px 14px rgba(0,0,0,.15)\n    );\n}\n\n.lm-chat-info {\n    background: white;\n    border: 1px solid #DFE7F3;\n    border-radius: 17px;\n    padding: 17px;\n    min-height: 117px;\n    box-shadow: 0 4px 18px rgba(20,43,80,.05);\n    transition: transform .18s ease,\n                box-shadow .18s ease;\n}\n\n.lm-chat-info:hover {\n    transform: translateY(-3px);\n    box-shadow: 0 8px 20px rgba(20,43,80,.1);\n}\n\n.lm-chat-info-icon {\n    display: inline-flex;\n    justify-content: center;\n    align-items: center;\n    width: 36px;\n    height: 36px;\n    font-size: 20px;\n    border-radius: 11px;\n    margin-bottom: 10px;\n}\n\n.lm-chat-info-label {\n    color: #64748B;\n    font-size: 11px;\n    margin-bottom: 4px;\n}\n\n.lm-chat-info-value {\n    color: #142B50;\n    font-weight: 800;\n    font-size: 14px;\n    overflow-wrap: anywhere;\n}\n\n.lm-chat-section-title {\n    color: #142B50;\n    font-weight: 750;\n    font-size: 16px;\n    margin: 18px 0 8px;\n}\n\n.lm-chat-tip {\n    border-left: 3px solid #14B8A6;\n    background: #EAF8F5;\n    color: #246B64;\n    padding: 11px 15px;\n    border-radius: 0 9px 9px 0;\n    font-size: 12px;\n    margin: 8px 0 15px;\n}\n\n/* CHAT BUBBLES */\n\n[data-testid="stChatMessage"] {\n    background: transparent !important;\n    border: none !important;\n    box-shadow: none !important;\n    padding: 7px 0 !important;\n    margin-bottom: 6px !important;\n}\n\n[data-testid="stChatMessageContent"] {\n    max-width: 85% !important;\n    padding: 15px 19px !important;\n    border-radius: 19px !important;\n    line-height: 1.7 !important;\n}\n\n[data-testid="stChatMessage"]:has(\n    [data-testid="stChatMessageAvatarAssistant"]\n) [data-testid="stChatMessageContent"] {\n    background: #FFFFFF !important;\n    border: 1px solid #DFE7F2 !important;\n    box-shadow: 0 3px 14px rgba(20,43,80,.045) !important;\n    border-bottom-left-radius: 5px !important;\n}\n\n[data-testid="stChatMessage"]:has(\n    [data-testid="stChatMessageAvatarUser"]\n) [data-testid="stChatMessageContent"] {\n    background: linear-gradient(\n        125deg,#245DCD,#2563EB\n    ) !important;\n    color: #FFFFFF !important;\n    border-bottom-right-radius: 5px !important;\n}\n\n[data-testid="stChatMessageAvatarAssistant"] {\n    background: linear-gradient(\n        135deg,#2563EB,#0D9488\n    ) !important;\n    border-radius: 13px !important;\n    width: 38px !important;\n    height: 38px !important;\n}\n\n/* BUTTONS */\n\n[data-testid="stMain"] .stButton > button {\n    border: 1px solid #D9E5F6;\n    border-radius: 12px !important;\n    background-color: #FFFFFF;\n    color: #2457B2;\n    font-weight: 600;\n    min-height: 44px;\n    transition: all .18s ease;\n}\n\n[data-testid="stMain"] .stButton > button:hover:not(:disabled) {\n    background: #EAF2FF;\n    border-color: #2563EB;\n    box-shadow: 0 4px 12px rgba(37,99,235,.09);\n}\n\n/* CHAT INPUT */\n\n[data-testid="stChatInput"] {\n    background: white !important;\n    border: 1px solid #BFD3EF !important;\n    border-radius: 18px !important;\n    box-shadow: 0 6px 24px rgba(20,43,80,.09) !important;\n    padding: 5px !important;\n}\n\n[data-testid="stChatInput"]:focus-within {\n    border-color: #2563EB !important;\n    box-shadow: 0 0 0 3px rgba(37,99,235,.10) !important;\n}\n\n[data-testid="stChatInput"] [data-baseweb] {\n    border-color: transparent !important;\n    box-shadow: none !important;\n    background: transparent !important;\n}\n\n[data-testid="stChatInput"] textarea {\n    background: transparent !important;\n    border: none !important;\n    outline: none !important;\n    box-shadow: none !important;\n    color: #142B50 !important;\n}\n\n[data-testid="stChatInput"] textarea:focus {\n    outline: none !important;\n    box-shadow: none !important;\n}\n\n[data-testid="stChatInput"] button:not(:disabled) {\n    color: white !important;\n    background: #2563EB !important;\n    border-radius: 10px !important;\n}\n\n[data-testid="stChatInput"] button:disabled {\n    background: #EDF2F7 !important;\n    color: #94A3B8 !important;\n}\n\n[data-testid="stBottomBlockContainer"] {\n    background: #F1F5FB !important;\n}\n\n/* RESPONSIVE */\n\n@media (max-width: 768px) {\n\n    .lm-chat-hero-v4 {\n        padding: 23px;\n    }\n\n    .lm-chat-robot {\n        width: 85px;\n    }\n\n    .lm-chat-info {\n        min-height: auto;\n    }\n\n    [data-testid="stChatMessageContent"] {\n        max-width: 93% !important;\n    }\n}\n\n@media (max-width: 480px) {\n\n    .lm-chat-robot {\n        display: none;\n    }\n}\n\n@media (prefers-reduced-motion: reduce) {\n\n    .lm-chat-info,\n    [data-testid="stMain"] .stButton > button {\n        transition: none !important;\n        transform: none !important;\n    }\n\n}\n\n</style>\n', unsafe_allow_html=True)
    typed = st.chat_input("Tanyakan materi dari buku...")

    if _lm_quick_prompt and not typed:
        typed = _lm_quick_prompt
    prompt = None
    display = None
    fast_mode = not st.session_state.get("lm_ai_auto", False)
    direct = None

    if ai_clicked:
        prompt = last_query or anchor
        display = "Jelaskan dengan AI"
        fast_mode = False
    elif typed and typed.strip():
        prompt = typed.strip()
        display = prompt
        command = command_text(prompt)
        if command in ai_commands:
            if anchor:
                prompt = anchor
                fast_mode = False
            else:
                direct = "Tanyakan materi terlebih dahulu ya. Setelah itu, kamu bisa meminta penjelasan AI."
        elif command in fast_commands:
            direct = "Untuk jawaban cepat dari buku, matikan tombol **Penjelasan AI** di atas. Silakan tanyakan materi yang ingin kamu pelajari."
        elif detect_intent(prompt) in {"example", "simplify"}:
            fast_mode = False

    if prompt:
        if direct is not None:
            # Commands are not learning topics and must not enter the retrieval context.
            st.session_state.ai_messages.append({"role": "user", "content": display})
            st.session_state.ai_messages.append({"role": "assistant", "content": direct, "offer_ai": False})
            st.rerun()

        st.session_state.ai_messages.append({"role": "user", "content": prompt, "display": display})

        with st.chat_message("user"):
            st.markdown(display)

        with st.chat_message("assistant"):
            output = st.empty()
            output.markdown("_LearnMate sedang mengetik..._")
            # Lapisan keamanan: validasi input, blokir prompt injection,
            # validasi referensi terhadap metadata/PDF, tangani error, catat log.
            response = safe_knowledge_call(
                ask_knowledge,
                prompt,
                selected_book,
                fast_mode=fast_mode,
                history=history,
                on_update=output.markdown
            )
            output.markdown(response)

        st.session_state.ai_messages.append({
            "role": "assistant", "content": response,
            "offer_ai": fast_mode and "**Referensi buku:**" in response
        })
        st.rerun()

    st.divider()

    st.caption(
        "SIJ LearnMate AI | Universitas Airlangga 2026"
    )

    st.stop()





# MODE LATIHAN MANUAL MULTI-MAPEL

if mode == "Latihan Adaptif":

    # LEARNMATE_ADAPTIVE_STUDIO_V6
    st.markdown('\n<style>\n\n/* ADAPTIVE LEARNING STUDIO V6 */\n\n[data-testid="stMain"] {\n    background:\n        radial-gradient(\n            circle at 95% 0%,\n            rgba(124,58,237,.12),\n            transparent 32%\n        ),\n        radial-gradient(\n            circle at 5% 85%,\n            rgba(20,184,166,.08),\n            transparent 30%\n        ),\n        #F4F5FB !important;\n}\n\n[data-testid="stMain"]::before {\n    display: none !important;\n}\n\n[data-testid="stMainBlockContainer"],\n[data-testid="stMain"] .block-container {\n    max-width: 1250px !important;\n    padding-top: 1.8rem !important;\n    padding-bottom: 3rem !important;\n}\n\n/* HERO BANNER */\n\n.lm-adaptive-kicker {\n    font-size: 11px;\n    color: #64748B;\n    letter-spacing: 1.7px;\n    font-weight: 800;\n    margin-bottom: 10px;\n}\n\n.lm-adaptive-hero {\n    position: relative;\n    overflow: hidden;\n    display: flex;\n    align-items: center;\n    gap: 26px;\n\n    background: linear-gradient(\n        115deg,\n        #172B55 0%,\n        #5146BD 60%,\n        #7C3AED 100%\n    );\n\n    padding: 28px 34px;\n    border-radius: 24px;\n    color: white;\n\n    box-shadow:\n        0 12px 30px rgba(81,70,189,.18);\n}\n\n.lm-adaptive-hero::after {\n    content: "";\n    position: absolute;\n    width: 300px;\n    height: 300px;\n    right: -80px;\n    top: -100px;\n    background: rgba(255,255,255,.04);\n    border: 1px solid rgba(255,255,255,.13);\n    border-radius: 50%;\n    pointer-events: none;\n}\n\n.lm-adaptive-copy {\n    flex: 1;\n    position: relative;\n    z-index: 1;\n}\n\n.lm-adaptive-label {\n    font-size: 10px;\n    font-weight: 800;\n    color: #DDD6FE;\n    letter-spacing: 1.6px;\n}\n\n.lm-adaptive-title {\n    font-size: clamp(26px,3vw,40px);\n    font-weight: 800;\n    line-height: 1.2;\n    margin: 10px 0;\n    color: #FFFFFF;\n}\n\n.lm-adaptive-description {\n    color: #EDE9FE;\n    font-size: 14px;\n    line-height: 1.7;\n}\n\n.lm-adaptive-tags {\n    display: flex;\n    flex-wrap: wrap;\n    gap: 8px;\n    margin-top: 16px;\n}\n\n.lm-adaptive-tag {\n    border-radius: 30px;\n    background: rgba(255,255,255,.14);\n    border: 1px solid rgba(255,255,255,.16);\n    padding: 6px 12px;\n    font-size: 11px;\n    font-weight: 600;\n    color: white;\n}\n\n.lm-adaptive-art {\n    width: 150px;\n    flex-shrink: 0;\n    position: relative;\n    z-index: 1;\n}\n\n/* LEVEL CARDS */\n\n.lm-level-card {\n    padding: 15px 18px;\n    border-radius: 15px;\n    min-height: 85px;\n    display: flex;\n    align-items: center;\n    gap: 13px;\n    transition: transform .2s ease;\n}\n\n.lm-level-card:hover {\n    transform: translateY(-3px);\n}\n\n.lm-level-easy {\n    background: #E6F7EE;\n    border: 1px solid #C5EBD5;\n    color: #15803D;\n}\n\n.lm-level-medium {\n    background: #FFF5DC;\n    border: 1px solid #F5E3AF;\n    color: #A16207;\n}\n\n.lm-level-hard {\n    background: #FCE8EE;\n    border: 1px solid #F4C7D5;\n    color: #BE123C;\n}\n\n.lm-level-icon {\n    font-size: 27px;\n    flex-shrink: 0;\n}\n\n.lm-level-name {\n    font-size: 15px;\n    font-weight: 800;\n}\n\n.lm-level-detail {\n    font-size: 12px;\n    margin-top: 4px;\n}\n\n.lm-adaptive-rule {\n    background: #FFFFFF;\n    border: 1px solid #E2E5F3;\n    border-radius: 12px;\n    padding: 12px 16px;\n    color: #475569;\n    font-size: 12px;\n    line-height: 1.65;\n}\n\n/* STATISTIC CARDS */\n\n[data-testid="stMain"]\n[data-testid="stMetric"] {\n\n    background: white !important;\n    border: 1px solid #E3E6F3 !important;\n    border-top: 4px solid #7C3AED !important;\n    border-radius: 18px !important;\n\n    padding: 18px 22px !important;\n\n    box-shadow:\n        0 5px 20px rgba(45,38,100,.06);\n\n    transition: transform .18s ease,\n                box-shadow .18s ease;\n}\n\n[data-testid="stMain"]\n[data-testid="stMetric"]:hover {\n\n    transform: translateY(-4px);\n\n    box-shadow:\n        0 8px 22px rgba(45,38,100,.12);\n}\n\n[data-testid="stMain"]\n[data-testid="stMetricValue"] {\n\n    color: #24365F !important;\n    font-weight: 800 !important;\n    font-size: clamp(26px,3vw,36px) !important;\n}\n\n[data-testid="stMain"]\n[data-testid="stMetricLabel"] {\n\n    color: #64748B !important;\n}\n\n[data-testid="stMain"]\n[data-testid="stColumn"]:nth-child(1)\n[data-testid="stMetric"] {\n\n    border-top-color: #2563EB !important;\n}\n\n[data-testid="stMain"]\n[data-testid="stColumn"]:nth-child(2)\n[data-testid="stMetric"] {\n\n    border-top-color: #7C3AED !important;\n}\n\n[data-testid="stMain"]\n[data-testid="stColumn"]:nth-child(3)\n[data-testid="stMetric"] {\n\n    border-top-color: #0D9488 !important;\n}\n\n/* QUESTION CONTAINERS */\n\n[data-testid="stMain"]\n[data-testid="stVerticalBlockBorderWrapper"] {\n\n    background-color: #FFFFFF;\n    border-color: #E1E5F0 !important;\n    border-radius: 18px !important;\n}\n\n/* ANSWER OPTIONS */\n\n[data-testid="stMain"]\n[data-testid="stRadio"] label {\n\n    background: #FFFFFF;\n    border: 1px solid #E0E5F1;\n    border-radius: 12px;\n\n    padding: 13px 16px;\n    margin-bottom: 7px;\n\n    transition:\n        background .18s ease,\n        border-color .18s ease;\n}\n\n[data-testid="stMain"]\n[data-testid="stRadio"] label:hover {\n\n    background: #F4F0FF;\n    border-color: #A78BFA;\n}\n\n[data-testid="stMain"]\n[data-testid="stRadio"]\nlabel:has(input:checked) {\n\n    background: #EEE8FF;\n    border-color: #7C3AED;\n}\n\n/* MODERN BUTTONS */\n\n[data-testid="stMain"] .stButton > button {\n\n    border-radius: 12px !important;\n    min-height: 45px;\n    font-weight: 650 !important;\n\n    border-color: #DDD6FE;\n\n    transition:\n        background .18s ease,\n        box-shadow .18s ease,\n        transform .18s ease;\n}\n\n[data-testid="stMain"]\n.stButton > button:hover:not(:disabled) {\n\n    border-color: #7C3AED;\n    box-shadow: 0 5px 15px rgba(124,58,237,.13);\n    transform: translateY(-1px);\n}\n\n[data-testid="stMain"]\nbutton[kind="primary"] {\n\n    background: linear-gradient(\n        110deg,#5146BD,#7C3AED\n    ) !important;\n\n    color: #FFFFFF !important;\n    border: none !important;\n\n    box-shadow:\n        0 5px 15px rgba(124,58,237,.18);\n}\n\n/* PROGRESS BAR */\n\n[data-testid="stMain"]\n[data-testid="stProgress"]\n[role="progressbar"] > div {\n\n    background: linear-gradient(\n        90deg,#2563EB,#7C3AED,#0D9488\n    ) !important;\n\n    border-radius: 20px;\n}\n\n/* FEEDBACK */\n\n[data-testid="stMain"]\n[data-testid="stAlert"] {\n\n    border-radius: 14px !important;\n    line-height: 1.65;\n}\n\n/* CHAT BASED QUIZ */\n\n[data-testid="stChatMessage"] {\n\n    border: none !important;\n    box-shadow: none !important;\n    background: transparent !important;\n}\n\n[data-testid="stChatMessage"]:has(\n    [data-testid="stChatMessageAvatarAssistant"]\n) [data-testid="stChatMessageContent"] {\n\n    background: white !important;\n    border: 1px solid #E4E3F1 !important;\n    border-radius: 18px !important;\n}\n\n[data-testid="stChatMessage"]:has(\n    [data-testid="stChatMessageAvatarUser"]\n) [data-testid="stChatMessageContent"] {\n\n    background: #6347D5 !important;\n    color: white !important;\n}\n\n[data-testid="stChatInput"] {\n\n    background: #FFFFFF !important;\n    border: 1px solid #DDD6FE !important;\n    border-radius: 16px !important;\n}\n\n[data-testid="stChatInput"]:focus-within {\n\n    border-color: #7C3AED !important;\n    box-shadow: 0 0 0 3px rgba(124,58,237,.10);\n}\n\n[data-testid="stChatInput"] [data-baseweb] {\n\n    border-color: transparent !important;\n    box-shadow: none !important;\n}\n\n/* RESPONSIVE DESIGN */\n\n@media (max-width: 768px) {\n\n    .lm-adaptive-hero {\n        padding: 22px;\n        gap: 10px;\n    }\n\n    .lm-adaptive-art {\n        width: 85px;\n    }\n\n    .lm-level-card {\n        padding: 12px;\n    }\n\n}\n\n@media (max-width: 480px) {\n\n    .lm-adaptive-art {\n        display: none;\n    }\n\n}\n\n@media (prefers-reduced-motion: reduce) {\n\n    .lm-level-card,\n    [data-testid="stMetric"],\n    [data-testid="stMain"] button {\n\n        transition: none !important;\n        transform: none !important;\n    }\n\n}\n\n</style>\n', unsafe_allow_html=True)
    st.markdown('<div class="lm-adaptive-kicker">SIJ LEARNING WORKSPACE / ADAPTIVE LEARNING</div><div class="lm-adaptive-hero"><div class="lm-adaptive-copy"><div class="lm-adaptive-label">PERSONALIZED LEARNING EXPERIENCE</div><div class="lm-adaptive-title">Latihan Adaptif</div><div class="lm-adaptive-description">Tantang dirimu, tingkatkan kemampuan, dan belajar sesuai kecepatanmu. Setiap latihan membantu kamu berkembang.</div><div class="lm-adaptive-tags"><span class="lm-adaptive-tag">Personalized Learning</span><span class="lm-adaptive-tag">3 Level Kesulitan</span><span class="lm-adaptive-tag">Instant Feedback</span></div></div><div class="lm-adaptive-art"><svg viewBox="0 0 180 170" xmlns="http://www.w3.org/2000/svg"><circle cx="90" cy="80" r="75" fill="white" opacity=".07"/><ellipse cx="90" cy="154" rx="65" ry="8" fill="#172B55" opacity=".25"/><rect x="54" y="28" width="95" height="120" rx="12" fill="#DDD6FE" transform="rotate(8 100 85)"/><rect x="34" y="23" width="98" height="124" rx="12" fill="#FFFFFF"/><rect x="62" y="13" width="42" height="19" rx="6" fill="#C4B5FD"/><rect x="46" y="43" width="18" height="18" rx="5" fill="#DCFCE7"/><path d="M50 52 l4 4 l7 -9" stroke="#15803D" stroke-width="3" stroke-linecap="round" fill="none"/><rect x="74" y="46" width="43" height="5" rx="2" fill="#B7AED8"/><rect x="74" y="55" width="32" height="4" rx="2" fill="#E0DBF1"/><rect x="46" y="76" width="18" height="18" rx="5" fill="#DCFCE7"/><path d="M50 85 l4 4 l7 -9" stroke="#15803D" stroke-width="3" stroke-linecap="round" fill="none"/><rect x="74" y="79" width="43" height="5" rx="2" fill="#B7AED8"/><rect x="74" y="88" width="32" height="4" rx="2" fill="#E0DBF1"/><rect x="46" y="109" width="18" height="18" rx="5" fill="#EDE9FE"/><path d="M50 118 l4 4 l7 -9" stroke="#7C3AED" stroke-width="3" stroke-linecap="round" fill="none"/><rect x="74" y="112" width="43" height="5" rx="2" fill="#B7AED8"/><rect x="74" y="121" width="32" height="4" rx="2" fill="#E0DBF1"/><path d="M15 25 v14 M8 32 h14 M158 104 v14 M151 111 h14" stroke="#FDE68A" stroke-width="2" stroke-linecap="round"/><circle cx="155" cy="30" r="6" fill="#5EEAD4"/></svg></div></div>', unsafe_allow_html=True)
    with st.expander(
        "Panduan tingkat kesulitan",
        expanded=False
    ):

        lm_level_cols = st.columns(3)

        levels = [
            (
                "easy",
                "&#127793;",
                "Level 1 - Mudah",
                "Penguatan konsep dasar"
            ),
            (
                "medium",
                "&#9889;",
                "Level 2 - Sedang",
                "Penerapan pemahaman"
            ),
            (
                "hard",
                "&#127942;",
                "Level 3 - Sulit",
                "Tantangan lebih tinggi"
            )
        ]

        for lm_col, lm_level in zip(
            lm_level_cols, levels
        ):

            lm_style, lm_icon, lm_name, lm_detail = lm_level

            with lm_col:

                st.markdown(
                    '<div class="lm-level-card lm-level-'
                    + lm_style + '">'
                    '<div class="lm-level-icon">'
                    + lm_icon + '</div>'
                    '<div>'
                    '<div class="lm-level-name">'
                    + lm_name + '</div>'
                    '<div class="lm-level-detail">'
                    + lm_detail + '</div>'
                    '</div></div>',
                    unsafe_allow_html=True
                )

        st.markdown(
            '<div class="lm-adaptive-rule">'
            '<strong>Naik level:</strong> '
            '3 jawaban benar berturut-turut.'
            '<br>'
            '<strong>Turun level:</strong> '
            '2 jawaban salah berturut-turut.'
            '</div>',
            unsafe_allow_html=True
        )

    render_manual_quiz()

    st.divider()

    st.caption(
        "SIJ LearnMate AI | Universitas Airlangga 2026"
    )

    st.stop()


# INISIALISASI SESSION STATE

defaults = {
    "started": False,
    "finished": False,
    "level": 1,
    "score": 0,
    "correct_count": 0,
    "total": 0,
    "correct_streak": 0,
    "wrong_streak": 0,
    "used_ids": [],
    "level_history": [],
    "question": None,
    "stage": "answer",
    "messages": [],
    "topic": topics[0],
    "target": 10
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

s = st.session_state

# FUNGSI PERCAKAPAN

def add_message(role, content):
    s.messages.append({
        "role": role,
        "content": content
    })

# FUNGSI MENAMPILKAN SOAL

def next_question():

    if s.total >= s.target:
        s.finished = True
        s.question = None
        return

    question = get_question(
        data,
        s.topic,
        s.level,
        s.used_ids
    )

    if question is None:
        s.finished = True
        s.question = None
        add_message(
            "assistant",
            "Bank soal untuk topik ini sudah habis."
        )
        return

    s.question = question
    s.used_ids.append(question["id"])
    s.level_history.append(question["level"])
    s.stage = "answer"

    options = "\n\n".join(
        f"**{key}.** {value}"
        for key, value in question["pilihan"].items()
    )

    message = (
        f"**Soal {s.total + 1}**\n\n"
        f"Level: {get_level_name(question['level'])}"
        f"\n\n{question['pertanyaan']}"
        f"\n\n{options}"
    )

    add_message("assistant", message)

# FUNGSI PEMBAHASAN

def show_explanation():

    question = s.question

    answer = question["jawaban"]

    explanation = (
        f"**Kunci jawaban:** "
        f"{answer}. {question['pilihan'][answer]}"
        f"\n\n**Pembahasan:**\n"
        f"{question['pembahasan']}"
        f"\n\n**Referensi:**\n"
        f"{question['sumber']}"
        f"\n\nHalaman buku: "
        f"{question['halaman_buku']}"
        f"\n\nHalaman PDF: "
        f"{question.get('halaman_pdf', '-')}"
    )

    add_message("assistant", explanation)

    s.stage = "next"

# SIDEBAR

with st.sidebar:

    st.header("Pengaturan Belajar")

    selected_topic = st.selectbox(
        "Pilih topik",
        topics,
        disabled=s.started
    )

    available_count = sum(
        q["topik"] == selected_topic
        for q in data
    )

    question_count = st.selectbox(
        "Jumlah soal",
        sorted({
            min(5, available_count),
            min(10, available_count),
            min(15, available_count)
        }),
        disabled=s.started
    )

    st.divider()

    st.write("**Kelas:** VIII")
    st.write("**Mata pelajaran:** Informatika")

    st.divider()

    st.subheader("Progress Belajar")

    st.metric(
        "Level adaptif",
        get_level_name(s.level)
    )

    st.metric("Skor", s.score)

    st.metric(
        "Jawaban benar",
        s.correct_count
    )

    st.metric(
        "Soal dijawab",
        f"{s.total}/{s.target}"
    )

    st.progress(
        min(s.total / max(s.target, 1), 1.0)
        if s.started else 0.0
    )

    if st.button("Reset latihan"):

        for key in defaults:
            if key in st.session_state:
                del st.session_state[key]

        st.rerun()

# HALAMAN AWAL

if not s.started:

    st.subheader("Selamat Datang!")

    st.write(
        "Halo! Aku LearnMate, teman belajarmu."
    )

    st.write(
        "Ayo berlatih soal Informatika "
        "sesuai dengan kemampuanmu."
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Bank Soal", len(data))

    with col2:
        st.metric("Tingkat Kesulitan", 3)

    with col3:
        st.metric("Topik", len(topics))

    st.info(
        "Tingkat kesulitan akan naik setelah "
        "3 jawaban benar berturut-turut dan "
        "turun setelah 2 jawaban salah "
        "berturut-turut."
    )

    if st.button(
        "Mulai Belajar",
        type="primary"
    ):

        s.started = True
        s.topic = selected_topic
        s.target = question_count

        add_message(
            "assistant",
            f"Halo! Mari belajar topik "
            f"{s.topic}. Kita mulai dari "
            f"level mudah, ya!"
        )

        next_question()

        st.rerun()

# MENAMPILKAN RIWAYAT CHAT

for message in s.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# SISTEM INTERAKSI KUIS

if s.started and not s.finished:

    question = s.question

    if s.stage in ["answer", "retry"]:

        if s.stage == "retry":
            st.warning(
                "Coba jawab sekali lagi "
                "berdasarkan petunjuk."
            )

        answer = st.chat_input(
            "Ketik jawaban A, B, C, atau D..."
        )

        if answer:

            result = check_answer(
                answer,
                question
            )

            if result is None:

                st.error(
                    "Masukkan jawaban yang valid."
                )

            else:

                add_message("user", answer)

                if s.stage == "answer":

                    s.total += 1
                    old_level = s.level

                    if result:

                        s.correct_count += 1

                        s.score = calculate_score(
                            s.score,
                            True
                        )

                    (
                        s.level,
                        s.correct_streak,
                        s.wrong_streak
                    ) = process_performance(
                        s.level,
                        s.correct_streak,
                        s.wrong_streak,
                        result
                    )

                    if result:

                        add_message(
                            "assistant",
                            "✅ Jawaban kamu benar!"
                        )

                        show_explanation()

                    else:

                        add_message(
                            "assistant",
                            "Jawabanmu belum tepat."
                            "\n\n**Petunjuk:** "
                            + question["petunjuk"]
                        )

                        s.stage = "retry"

                    add_message(
                        "assistant",
                        get_level_feedback(
                            old_level,
                            s.level
                        )
                    )

                elif s.stage == "retry":

                    if result:

                        add_message(
                            "assistant",
                            "✅ Sekarang jawabanmu "
                            "sudah benar!"
                        )

                    else:

                        add_message(
                            "assistant",
                            "Tidak apa-apa. Mari "
                            "pelajari pembahasannya."
                        )

                    show_explanation()

                st.rerun()

    elif s.stage == "next":

        button_label = (
            "Lihat Hasil Latihan"
            if s.total >= s.target
            else "Soal Berikutnya"
        )

        if st.button(
            button_label,
            type="primary"
        ):

            next_question()

            st.rerun()

# HASIL AKHIR LATIHAN

if s.finished:

    st.divider()

    st.header("Hasil Akhir Latihan")

    accuracy = calculate_accuracy(
        s.correct_count,
        s.total
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Skor akhir",
            f"{s.score}/{s.total * 10}"
        )

        st.metric(
            "Jawaban benar",
            s.correct_count
        )

    with col2:

        st.metric(
            "Akurasi",
            f"{accuracy:.2f}%"
        )

        st.metric(
            "Jawaban salah",
            s.total - s.correct_count
        )

    with col3:

        st.metric(
            "Level akhir",
            get_level_name(s.level)
        )

        st.metric(
            "Jumlah soal",
            s.total
        )

    st.subheader("Perkembangan Level Soal")

    if s.level_history:

        st.line_chart(
            {
                "Level": s.level_history
            }
        )

    st.subheader("Rekomendasi Belajar")

    if accuracy >= 80:

        st.success(
            "Bagus! Lanjutkan ke materi berikutnya."
        )

    elif accuracy >= 60:

        st.warning(
            "Ulangi beberapa latihan untuk "
            "memperkuat pemahamanmu."
        )

    else:

        st.info(
            "Pelajari kembali materi dasar "
            "sebelum melanjutkan latihan."
        )

    if st.button("Mulai Latihan Baru"):

        for key in defaults:

            if key in st.session_state:
                del st.session_state[key]

        st.rerun()

# FOOTER

st.divider()

st.caption(
    "SIJ LearnMate AI | "
    "Magister Sains Informasi dan Perpustakaan | "
    "Universitas Airlangga 2026"
)






