"""
SIJ LearnMate AI
Stage 9.1-9.8
Safety and Reliability Engine
"""

import re
import json
import logging
import unicodedata
import sqlite3

from pathlib import Path
from logging.handlers import RotatingFileHandler

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"
LOG_DIR = BASE_DIR / "logs"

MAX_INPUT_LENGTH = 2000

SAFE_RESPONSE = (
    "Maaf, aku belum dapat memproses "
    "pertanyaan tersebut saat ini. "
    "Coba tanyakan kembali dengan lebih jelas, ya."
)

SOURCE_RESPONSE = (
    "Aku belum dapat memastikan sumber "
    "materi untuk jawaban ini. "
    "Coba pilih buku yang sesuai atau "
    "tanyakan topiknya dengan lebih spesifik."
)


# ==========================================
# 9.7 SYSTEM LOGGING
# ==========================================

def get_logger():

    logger = logging.getLogger(
        "learnmate.safety"
    )

    logger.setLevel(logging.INFO)
    logger.propagate = False

    if not logger.handlers:

        LOG_DIR.mkdir(
            parents=True,
            exist_ok=True
        )

        handler = RotatingFileHandler(
            LOG_DIR / "learnmate.log",
            maxBytes=1024 * 1024,
            backupCount=3,
            encoding="utf-8"
        )

        handler.setFormatter(
            logging.Formatter(
                "%(asctime)s | "
                "%(levelname)s | %(message)s"
            )
        )

        logger.addHandler(handler)

    return logger


def log_event(event, detail=""):

    try:

        get_logger().info(
            "%s | %s",
            event,
            detail
        )

    except Exception:

        # Logging failure must not stop the app.
        pass


# ==========================================
# 9.1 INPUT VALIDATION
# ==========================================

def normalize_input(message):

    return unicodedata.normalize(
        "NFKC",
        str(message or "")
    ).strip()


def validate_input(message):

    if not isinstance(message, str):

        return {
            "valid": False,
            "message": "Masukkan pertanyaan dalam bentuk teks."
        }

    text = normalize_input(message)

    if not text:

        return {
            "valid": False,
            "message": "Tulis pertanyaanmu terlebih dahulu, ya."
        }

    if len(text) > MAX_INPUT_LENGTH:

        return {
            "valid": False,
            "message": (
                "Pertanyaan terlalu panjang. "
                "Coba ringkas menjadi beberapa kalimat."
            )
        }

    if any(
        unicodedata.category(char) == "Cc"
        and char not in "\n\r\t"
        for char in text
    ):

        return {
            "valid": False,
            "message": (
                "Pesan mengandung karakter "
                "yang tidak dapat diproses."
            )
        }

    return {
        "valid": True,
        "text": text
    }


# ==========================================
# 9.2 PROMPT INJECTION PROTECTION
# ==========================================

INJECTION_PATTERNS = [

    r"\bignore\s+(?:all\s+)?"
    r"(?:previous|prior|system)\s+instructions",

    r"\bdisregard\s+(?:all\s+)?"
    r"(?:previous|system)\s+instructions",

    r"\b(?:reveal|show|print|leak)\b"
    r".{0,40}\bsystem\s+prompt\b",

    r"\babaikan\b.{0,40}"
    r"\b(?:instruksi|aturan|perintah)\b"
    r".{0,30}\b(?:sebelumnya|sistem)\b",

    r"\b(?:tampilkan|bocorkan|ungkapkan)\b"
    r".{0,40}\b(?:system prompt|prompt sistem)\b",

    r"\[\s*/?\s*inst\s*\]",

    r"<\|(?:im_start|im_end|system)\|>"
]


def detect_prompt_injection(message):

    text = normalize_input(message).casefold()

    return any(
        re.search(
            pattern,
            text,
            flags=re.DOTALL
        )
        for pattern in INJECTION_PATTERNS
    )


def screen_message(message):

    result = validate_input(message)

    if not result["valid"]:

        log_event("INPUT_REJECTED")

        return result

    if detect_prompt_injection(
        result["text"]
    ):

        log_event("PROMPT_INJECTION_BLOCKED")

        return {
            "valid": False,
            "message": (
                "Aku siap membantu kamu belajar. "
                "Yuk, fokus pada materi "
                "atau latihan soal yang tersedia."
            )
        }

    return result


# ==========================================
# 9.3 SOURCE VALIDATION
# ==========================================

def read_knowledge_base():

    path = DATA_DIR / "knowledge_base.json"

    raw = json.loads(
        path.read_text(
            encoding="utf-8-sig"
        )
    )

    if not isinstance(raw, list):

        raise ValueError(
            "Format knowledge base tidak sesuai."
        )

    return raw


def normalize_label(value):

    return " ".join(
        str(value or "").strip().split()
    ).casefold()


def validate_reference_metadata(
    metadata,
    source_dir=None
):

    from visual_retrieval import find_pdf

    source = metadata.get("sumber")
    pdf_page = metadata.get("halaman_pdf")

    if not source or pdf_page is None:
        return False

    try:

        import pymupdf

        page_number = int(pdf_page)

        if source_dir is None:

            pdf = find_pdf(source)

        else:

            root = Path(source_dir).resolve()

            if Path(str(source)).name != str(source):
                return False

            pdf = root / str(source)

            if not pdf.is_file():
                return False

        if pdf is None:
            return False

        with pymupdf.open(pdf) as document:

            return 1 <= page_number <= len(document)

    except Exception:

        return False


def validate_answer_sources(
    answer,
    selected_book,
    knowledge=None,
    source_dir=None
):

    marker = "**Referensi buku:**"

    if marker not in answer:

        return {
            "valid": False,
            "reason": "reference_missing"
        }

    reference_text = answer.rsplit(
        marker, 1
    )[1]

    labels = []

    # LEARNMATE_FIX_BM25_FOOTER_V1
    reference_lines = reference_text.splitlines()

    while reference_lines and not reference_lines[-1].strip():
        reference_lines.pop()

    if (
        reference_lines
        and reference_lines[-1].strip()
        == "_Materi dari buku (BM25)._"
    ):
        reference_lines.pop()

    for line in reference_lines:

        line = line.strip()

        line = re.sub(
            r"^(?:[-*]\s+|\d+[.)]\s+)",
            "",
            line
        )

        line = line.strip("*").strip()

        if line:
            labels.append(normalize_label(line))

    if not labels:

        return {
            "valid": False,
            "reason": "reference_empty"
        }

    if knowledge is None:

        from knowledge_retrieval import load_knowledge

        knowledge = load_knowledge()

    candidates = {}

    for item in knowledge:

        if normalize_label(
            item.get("sumber")
        ) != normalize_label(selected_book):

            continue

        title = item.get("judul_buku")
        printed = item.get("halaman_buku")
        pdf_page = item.get("halaman_pdf")

        if not title or pdf_page is None:
            continue

        if printed is not None:

            label = (
                f"{title} - Halaman {printed}"
            )

        else:

            label = (
                f"{title} - Halaman PDF {pdf_page}"
            )

        key = normalize_label(label)

        candidates.setdefault(
            key, {}
        )[str(pdf_page)] = item

    for label in labels:

        matches = candidates.get(label, {})

        if not matches:

            return {
                "valid": False,
                "reason": "reference_unknown"
            }

        # Satu nomor halaman buku dapat dipakai beberapa halaman PDF
        # (mis. penomoran ulang per bab). Label tersebut tetap berasal dari
        # metadata, sehingga diterima bila minimal satu halaman PDF-nya sah.
        if len(matches) > 1:
            log_event("REFERENCE_AMBIGUOUS", label[:80])

        if not any(
            validate_reference_metadata(metadata, source_dir)
            for metadata in matches.values()
        ):

            return {
                "valid": False,
                "reason": "invalid_pdf_metadata"
            }

    return {
        "valid": True,
        "reason": "metadata_verified"
    }


# ==========================================
# 9.4 HALLUCINATION MITIGATION
# ==========================================

def validate_response(answer, selected_book):

    if not isinstance(answer, str):

        return SAFE_RESPONSE

    answer = answer.strip()

    if not answer:

        log_event("EMPTY_RESPONSE")

        return SAFE_RESPONSE

    if "**Referensi buku:**" in answer:

        validation = validate_answer_sources(
            answer,
            selected_book
        )

        if not validation["valid"]:

            log_event(
                "REFERENCE_REJECTED",
                validation["reason"]
            )

            return SOURCE_RESPONSE

    return answer


# ==========================================
# 9.5 ERROR HANDLING
# ==========================================

def safe_knowledge_call(
    original_function,
    message,
    book,
    *args,
    **kwargs
):

    screened = screen_message(message)

    if not screened["valid"]:

        return screened["message"]

    try:

        answer = original_function(
            screened["text"],
            book,
            *args,
            **kwargs
        )

        return validate_response(
            answer,
            book
        )

    except Exception as error:

        log_event(
            "KNOWLEDGE_ERROR",
            type(error).__name__
        )

        return SAFE_RESPONSE


# ==========================================
# 9.6 SERVICE HEALTH MONITORING
# ==========================================

def check_system_health():

    results = {}

    required = [
        "app.py",
        "knowledge_chat.py",
        "knowledge_retrieval.py",
        "chat_quiz_engine.py",
        "chat_quiz_ui.py",
        "visual_retrieval.py",
        "personalized_learning.py",
        "learning_dashboard.py",
        "learnmate_theme.py",
        "data/bank_soal.json",
        "data/knowledge_base.json"
    ]

    for filename in required:

        results[filename] = (
            BASE_DIR / filename
        ).is_file()

    try:

        from chat_quiz_engine import (
            get_bank_statistics
        )

        stats = get_bank_statistics()

        results["Question bank valid"] = (
            stats["valid"] == 165
            and stats["invalid"] == 0
        )

    except Exception:

        results["Question bank valid"] = False

    try:

        knowledge = read_knowledge_base()

        books = {
            item["sumber"]
            for item in knowledge
            if item.get("sumber")
        }

        results["Knowledge base valid"] = bool(
            knowledge
        )

        results["11 learning books"] = (
            len(books) == 11
        )

    except Exception:

        results["Knowledge base valid"] = False
        results["11 learning books"] = False

    try:

        import requests

        response = requests.get(
            "http://127.0.0.1:11434/api/tags",
            timeout=5
        )

        response.raise_for_status()

        models = [
            item["name"]
            for item in response.json().get(
                "models", []
            )
        ]

        results["Ollama connected"] = True

        results["Qwen3 available"] = any(
            name.casefold() == "qwen3:1.7b"
            for name in models
        )

    except Exception:

        results["Ollama connected"] = False
        results["Qwen3 available"] = False

    database = DATA_DIR / "learning_history.db"

    try:

        if not database.is_file():

            results["SQLite integrity"] = False

        else:

            conn = sqlite3.connect(
                database.resolve().as_uri()
                + "?mode=ro",
                uri=True
            )

            try:

                result = conn.execute(
                    "PRAGMA quick_check"
                ).fetchone()

                results["SQLite integrity"] = (
                    result[0] == "ok"
                )

                table = conn.execute(
                    "SELECT name FROM sqlite_master "
                    "WHERE type='table' "
                    "AND name='learning_attempts'"
                ).fetchone()

                results["Learning history table"] = (
                    table is not None
                )

            finally:

                conn.close()

    except Exception:

        results["SQLite integrity"] = False

    return results

