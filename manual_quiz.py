import streamlit as st
import pandas as pd

import re

from subject_catalog import get_subject_catalog as _get_subject_catalog
from knowledge_retrieval import load_knowledge

try:
    from knowledge_retrieval import is_non_material
except ImportError:  # versi lama knowledge_retrieval
    def is_non_material(item):
        return False
from visual_retrieval import render_book_page, find_pdf


@st.cache_data(ttl=3600, show_spinner=False)
def get_subject_catalog():
    # Katalog jarang berubah; simpan di memori agar setiap klik tidak lambat.
    return _get_subject_catalog()


# ======================================
# BACAAN / CERITA UNTUK SOAL
# ======================================

# Nama kolom di bank soal yang mungkin berisi teks bacaan.
PASSAGE_KEYS = ("bacaan", "teks_bacaan", "wacana", "cerita", "stimulus", "konteks")

# "dalam cerita Mimi Marah?" -> "Mimi Marah"
TITLE_PATTERN = re.compile(
    r"(?:cerita|bacaan|teks|dongeng|puisi|lagu|kisah|fabel|hikayat)\s+"
    r"(?:yang\s+)?(?:berjudul\s+)?[\"“'‘]?([A-Z][^?\"”’.,;:!]{2,60})"
)


def _book_file(question, subject, grade, catalog):
    """Nama file PDF buku untuk soal ini."""
    source = str(question.get("sumber", "")).strip()
    # Nama sumber di bank soal bisa berbeda dari nama berkas
    # (mis. "informatika kelas 8 (1).pdf"); pakai hanya jika berkasnya ada.
    if source.lower().endswith(".pdf") and find_pdf(source):
        return source
    for item in catalog:
        if (str(item.get("mapel", "")).casefold() == str(subject).casefold()
                and normalize_grade(item.get("kelas")) == grade):
            return item.get("file")
    return None


def find_passage(question, subject, grade, catalog):
    """
    Mencari bacaan untuk soal:
    1. dari kolom bacaan di bank soal, jika ada;
    2. dari halaman buku yang memuat judul cerita yang disebut di soal;
    3. dari halaman PDF yang tercatat pada soal.
    """
    for key in PASSAGE_KEYS:
        text = str(question.get(key) or "").strip()
        if len(text) >= 40:
            return {"title": "", "text": text, "book": None, "pages": []}

    book = _book_file(question, subject, grade, catalog)
    if not book:
        return None

    match = TITLE_PATTERN.search(str(question.get("pertanyaan", "")))
    title = match.group(1).strip() if match else ""

    try:
        question_page = int(question.get("halaman_pdf"))
    except (TypeError, ValueError):
        question_page = None

    pages = []
    if title:
        title_key = " ".join(title.casefold().split())
        hits = sorted({
            int(item["halaman_pdf"])
            for item in load_knowledge()
            if item.get("sumber") == book
            and item.get("halaman_pdf") is not None
            and title_key in " ".join(str(item.get("teks", "")).casefold().split())
            and not is_non_material(item)  # lewati daftar isi / indeks
        })
        if hits:
            # Halaman awal cerita: yang terdekat sebelum/di halaman soal.
            before = [p for p in hits if question_page is None or p <= question_page]
            # Mundur ke halaman awal cerita: halaman berjudul sama yang berdekatan.
            if question_page is None:
                before = hits[:1]  # tanpa nomor halaman: ambil kemunculan pertama
            start = max(before) if before else hits[0]
            for page in sorted(before, reverse=True):
                if start - page <= 3:
                    start = page
            end = question_page if question_page and question_page >= start else start
            pages = list(range(start, min(end, start + 2) + 1))

    if not pages and question_page:
        pages = [question_page]

    if not pages:
        return None

    return {"title": title, "text": "", "book": book, "pages": pages}


def render_passage(passage, expanded=True):
    label = "📖 Bacaan" + (f": {passage['title']}" if passage.get("title") else "")
    with st.expander(label, expanded=expanded):
        if passage.get("text"):
            st.markdown(passage["text"])
            return
        shown = False
        if passage.get("book") and find_pdf(passage["book"]):
            for page in passage["pages"]:
                try:
                    image = render_book_page(passage["book"], page)
                except Exception as error:
                    print("Bacaan error:", error)
                    image = None
                if image:
                    st.image(image, caption=f"Halaman PDF {page}", use_container_width=True)
                    shown = True
        if not shown:
            # Cadangan: tampilkan teks halaman dari knowledge base.
            for page in passage.get("pages", []):
                for item in load_knowledge():
                    if (item.get("sumber") == passage.get("book")
                            and str(item.get("halaman_pdf")) == str(page)):
                        st.markdown(str(item.get("teks", "")))
                        shown = True
                        break
        if not shown:
            st.caption("Halaman bacaan belum dapat ditampilkan.")

from quiz_engine import (
    load_questions,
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


def normalize_grade(value):

    roman = {
        "I": 1, "II": 2, "III": 3,
        "IV": 4, "V": 5, "VI": 6,
        "VII": 7, "VIII": 8, "IX": 9,
        "X": 10, "XI": 11, "XII": 12
    }

    value = str(value).strip().upper()
    value = value.replace("KELAS ", "")

    if value in roman:
        return roman[value]

    try:
        return int(float(value))
    except ValueError:
        return None


def render_manual_quiz():

    data = load_questions()
    catalog = get_subject_catalog()

    st.subheader("Latihan Adaptif")

    if not catalog:
        st.error("Katalog mata pelajaran belum tersedia.")
        return

    # SESSION STATE

    if "manual_adaptive" not in st.session_state:

        st.session_state.manual_adaptive = {
            "started": False,
            "finished": False,
            "grade": None,
            "subject": "",
            "topic": "",
            "target": 0,
            "total": 0,
            "score": 0,
            "correct": 0,
            "level": 1,
            "correct_streak": 0,
            "wrong_streak": 0,
            "question": None,
            "stage": "answer",
            "used_ids": [],
            "level_history": [],
            "messages": [],
            "questions": []
        }

    s = st.session_state.manual_adaptive

    def add_message(role, text):

        s["messages"].append({
            "role": role,
            "content": text
        })

    # MEMILIH SOAL

    def next_question():

        if s["total"] >= s["target"]:

            s["finished"] = True
            s["question"] = None
            return

        q = get_question(
            s["questions"],
            s["topic"],
            s["level"],
            s["used_ids"]
        )

        if q is None:

            s["finished"] = True
            s["question"] = None
            return

        s["question"] = q
        s["stage"] = "answer"

        s["used_ids"].append(q["id"])
        s["level_history"].append(q["level"])

        choices = "\n\n".join(
            f"**{key}.** {value}"
            for key, value in q["pilihan"].items()
        )

        passage = find_passage(q, s["subject"], s["grade"], catalog)

        s["messages"].append({
            "role": "assistant",
            "content": (
                f"**Soal {s['total'] + 1}**"
                f"\n\nLevel: {get_level_name(q['level'])}"
                f"\n\n{q['pertanyaan']}"
                f"\n\n{choices}"
            ),
            "passage": passage
        })

    # PEMBAHASAN DAN REFERENSI

    def explanation():

        q = s["question"]
        key = q["jawaban"]

        printed = q.get("halaman_buku")
        pdf = q.get("halaman_pdf")

        source = str(
            q.get("sumber", s["subject"])
        )

        if source.lower().endswith(".pdf"):

            source = (
                f"{s['subject']} "
                f"Kelas {s['grade']}"
            )

        page = ""

        if printed is not None and str(printed).strip():

            page = f" - Halaman {printed}"

        elif pdf is not None:

            page = f" - Halaman PDF {pdf}"

        add_message(
            "assistant",
            f"**Kunci jawaban:** "
            f"{key}. {q['pilihan'][key]}"
            f"\n\n**Pembahasan:**\n"
            f"{q['pembahasan']}"
            f"\n\n**Referensi buku:**\n"
            f"{source}{page}"
        )

        s["stage"] = "next"

    # ======================================
    # PENGATURAN SIDEBAR
    # ======================================

    with st.sidebar:

        st.header("Pengaturan Latihan Adaptif")

        schools = [
            school
            for school in ["SD", "SMP", "SMA"]
            if any(
                item["jenjang"] == school
                for item in catalog
            )
        ]

        school = st.selectbox(
            "Jenjang pendidikan",
            schools,
            index=schools.index("SMP")
            if "SMP" in schools else 0,
            disabled=s["started"],
            key="manual_school"
        )

        school_books = [
            item for item in catalog
            if item["jenjang"] == school
        ]

        grades = sorted({
            item["kelas"]
            for item in school_books
        })

        grade = st.selectbox(
            "Pilih kelas",
            grades,
            format_func=lambda x: f"Kelas {x}",
            disabled=s["started"],
            key=f"manual_grade_{school}"
        )

        subjects = sorted({
            item["mapel"]
            for item in school_books
            if item["kelas"] == grade
        })

        subject = st.selectbox(
            "Mata pelajaran",
            subjects,
            disabled=s["started"],
            key=f"manual_subject_{grade}"
        )

        # FILTER BANK SOAL SESUAI MAPEL DAN KELAS

        filtered = [
            q for q in data
            if normalize_grade(q.get("kelas")) == grade
            and str(q.get("mapel", "")).strip().casefold()
            == subject.casefold()
        ]

        topics = sorted({
            q["topik"]
            for q in filtered
        })

        if topics:

            topic = st.selectbox(
                "Topik pembelajaran",
                topics,
                disabled=s["started"],
                key=f"manual_topic_{grade}_{subject}"
            )

            available = [
                q for q in filtered
                if q["topik"] == topic
            ]

            available_count = len(available)

            count_options = sorted({
                min(5, available_count),
                min(10, available_count),
                min(15, available_count)
            })

            count = st.selectbox(
                "Jumlah soal",
                count_options,
                disabled=s["started"],
                key=f"manual_count_{grade}_{subject}_{topic}"
            )

            st.caption(
                f"{available_count} soal tersedia."
            )

        else:

            topic = None
            available = []
            count = 0

            st.caption(
                "Bank soal belum tersedia."
            )

        st.divider()

        st.subheader("Progress Belajar")

        st.metric(
            "Level",
            get_level_name(s["level"])
        )

        st.metric("Skor", s["score"])

        st.metric(
            "Jawaban benar",
            s["correct"]
        )

        st.metric(
            "Soal dijawab",
            f"{s['total']}/{s['target']}"
        )

        progress = (
            s["total"] / s["target"]
            if s["target"] else 0
        )

        st.progress(min(progress, 1.0))

        if st.button("Reset Latihan"):

            del st.session_state.manual_adaptive

            st.rerun()

    # ======================================
    # HALAMAN AWAL
    # ======================================

    active_subject = (
        s["subject"] if s["started"] else subject
    )

    active_grade = (
        s["grade"] if s["started"] else grade
    )

    st.markdown(f"### {active_subject}")

    st.caption(
        f"Kelas {active_grade}"
    )

    if not s["started"]:

        if not available:

            st.warning(
                "Bank soal untuk mata pelajaran "
                "dan kelas ini belum tersedia."
            )

            st.info(
                "Silakan pilih mata pelajaran lain "
                "atau tambahkan soal ke bank soal."
            )

            return

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Soal tersedia",
            len(available)
        )

        c2.metric(
            "Tingkat kesulitan",
            len({q["level"] for q in available})
        )

        c3.metric(
            "Topik",
            len(topics)
        )

        st.info(
            "Ayo berlatih sesuai kemampuanmu. "
            "Tingkat kesulitan meningkat setelah "
            "3 jawaban benar berturut-turut dan "
            "menurun setelah 2 jawaban salah "
            "berturut-turut."
        )

        if st.button(
            "Mulai Latihan Adaptif",
            type="primary"
        ):

            s["started"] = True
            s["grade"] = grade
            s["subject"] = subject
            s["topic"] = topic
            s["target"] = count
            s["questions"] = available

            add_message(
                "assistant",
                f"Halo! Mari belajar {subject} "
                f"Kelas {grade}, topik {topic}. "
                "Kita mulai dari level mudah."
            )

            next_question()

            st.rerun()

        return

    # ======================================
    # RIWAYAT PERCAKAPAN
    # ======================================

    passage_indexes = [i for i, m in enumerate(s["messages"]) if m.get("passage")]
    latest_passage = passage_indexes[-1] if passage_indexes else None

    for number, message in enumerate(s["messages"]):

        with st.chat_message(message["role"]):

            if message.get("passage"):
                # Bacaan soal yang sedang dikerjakan terbuka; soal lama tertutup.
                render_passage(message["passage"], expanded=number == latest_passage)

            st.markdown(message["content"])

    # ======================================
    # HASIL AKHIR LATIHAN
    # ======================================

    if s["finished"]:

        accuracy = calculate_accuracy(
            s["correct"],
            s["total"]
        )

        st.divider()
        st.header("Hasil Akhir Latihan")

        st.write(
            f"**Mata pelajaran:** {s['subject']}"
        )

        st.write(
            f"**Topik:** {s['topic']}"
        )

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Skor akhir",
            f"{s['score']}/{s['total'] * 10}"
        )

        c2.metric(
            "Akurasi",
            f"{accuracy:.2f}%"
        )

        c3.metric(
            "Level akhir",
            get_level_name(s["level"])
        )

        st.write(
            f"Jawaban benar: {s['correct']}"
        )

        st.write(
            f"Jawaban salah: "
            f"{s['total'] - s['correct']}"
        )

        if s["level_history"]:

            st.subheader(
                "Perkembangan Tingkat Kesulitan"
            )

            chart = pd.DataFrame({
                "Soal": range(
                    1, len(s["level_history"]) + 1
                ),
                "Level": s["level_history"]
            })

            st.line_chart(
                chart,
                x="Soal",
                y="Level"
            )

        st.subheader("Rekomendasi Belajar")

        if accuracy >= 80:

            st.success(
                "Bagus! Lanjutkan ke materi berikutnya."
            )

        elif accuracy >= 60:

            st.warning(
                "Ulangi beberapa latihan."
            )

        else:

            st.info(
                "Pelajari kembali materi dasar."
            )

        if st.button("Mulai Latihan Baru"):

            del st.session_state.manual_adaptive

            st.rerun()

        return

    # ======================================
    # INTERAKSI SISWA
    # ======================================

    if s["stage"] in ["answer", "retry"]:

        answer = st.chat_input(
            "Ketik jawaban A, B, C, atau D..."
        )

        if answer:

            result = check_answer(
                answer,
                s["question"]
            )

            if result is None:

                st.error(
                    "Masukkan jawaban yang valid."
                )

                return

            add_message("user", answer)

            if s["stage"] == "answer":

                s["total"] += 1
                old_level = s["level"]

                if result:

                    s["correct"] += 1

                    s["score"] = calculate_score(
                        s["score"],
                        True
                    )

                (
                    s["level"],
                    s["correct_streak"],
                    s["wrong_streak"]
                ) = process_performance(
                    s["level"],
                    s["correct_streak"],
                    s["wrong_streak"],
                    result
                )

                if result:

                    add_message(
                        "assistant",
                        "Jawaban kamu benar!"
                    )

                    explanation()

                else:

                    add_message(
                        "assistant",
                        "Jawabanmu belum tepat."
                        "\n\n**Petunjuk:** "
                        + s["question"]["petunjuk"]
                        + "\n\nCoba jawab sekali lagi."
                    )

                    s["stage"] = "retry"

                add_message(
                    "assistant",
                    get_level_feedback(
                        old_level,
                        s["level"]
                    )
                )

            else:

                if result:

                    add_message(
                        "assistant",
                        "Sekarang jawabanmu benar!"
                    )

                else:

                    add_message(
                        "assistant",
                        "Mari pelajari pembahasannya."
                    )

                explanation()

            st.rerun()

    elif s["stage"] == "next":

        label = (
            "Lihat Hasil Latihan"
            if s["total"] >= s["target"]
            else "Soal Berikutnya"
        )

        if st.button(
            label,
            type="primary"
        ):

            next_question()

            st.rerun()


