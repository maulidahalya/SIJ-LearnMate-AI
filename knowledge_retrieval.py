import json
import re
import numpy as np

from pathlib import Path
from rank_bm25 import BM25Okapi
from functools import lru_cache

BASE_DIR = Path(__file__).resolve().parent

KNOWLEDGE_PATH = (
    BASE_DIR / "data" / "knowledge_base.json"
)

TOP_K = 4

# Ambang awal, perlu dikalibrasi
MIN_SCORE = 2.0

# Pengali skor untuk halaman yang memuat kalimat definisi.
DEFINITION_BOOST = 1.6

DEFINITION_QUESTION = re.compile(
    r"^(apa (itu|yang dimaksud|arti|maksud)|apakah|pengertian|definisi|arti)\b"
    r"|\b(adalah apa|itu apa|maksudnya apa|artinya apa)\b"
    r"|^apa\s+(?!saja|contoh|manfaat|perbedaan|beda|kegunaan)(\w+\s*){1,4}\??$"
)

STOPWORDS = {
    "apa", "itu", "yang", "dan", "di",
    "ke", "dari", "dengan", "untuk",
    "adalah", "ini", "pada", "atau",
    "saya", "aku", "kamu", "tolong",
    "jelaskan", "sebutkan", "dong",
    "bagaimana", "dimaksud"
}


def tokenize(text):

    words = re.findall(
        r"\w+",
        text.lower()
    )

    return [
        word for word in words
        if word not in STOPWORDS
    ]


@lru_cache(maxsize=1)
def load_knowledge():

    with open(
        KNOWLEDGE_PATH,
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


def get_books():

    data = load_knowledge()

    return sorted({
        item["sumber"]
        for item in data
    })


# HALAMAN NON-MATERI (daftar pustaka, daftar isi, glosarium, indeks, dll.)

BACK_MATTER_HEADING = re.compile(
    r"^\s*(daftar\s+(pustaka|isi|gambar|tabel|referensi|sumber gambar)|bibliografi|"
    r"glosarium|indeks|index|kata\s+pengantar|profil\s+(penulis|penelaah|editor|ilustrator|"
    r"penyunting|desainer|pelaku perbukuan)|biodata)\b",
    re.IGNORECASE | re.MULTILINE
)

CITATION = re.compile(r"\(\s*(19|20)\d{2}[a-z]?\s*\)\s*\.|,\s*(19|20)\d{2}\.\s")
TOC_LINE = re.compile(r"\.{4,}\s*\d+|\s\d{1,3}\s*$", re.MULTILINE)


# Penanda halaman depan buku (sampul, hak cipta, tim penyusun, prakata).
FRONT_MATTER_MARKERS = re.compile(
    r"\bISBN\b|hak\s+cipta|dilindungi\s+undang|penulis\s*:|penelaah|penyelia|"
    r"penyunting|ilustrator|penata\s+letak|desainer|diterbitkan\s+oleh|cetakan\s+ke|"
    r"\bprakata\b|petunjuk\s+penggunaan\s+buku|disclaimer|katalog\s+dalam\s+terbitan",
    re.IGNORECASE
)
COVER_PATTERN = re.compile(
    r"kementerian\s+pendidikan.*republik\s+indonesia", re.IGNORECASE | re.DOTALL
)


def is_non_material(item):
    """True jika halaman ini bukan isi materi (sampul, daftar pustaka, dll.)."""
    text = str(item.get("teks", ""))
    compact = " ".join(text.split())
    head = text[:300]

    # Halaman kosong / hampir kosong.
    if len(compact) < 40:
        return True
    # Sampul: nama kementerian + "Republik Indonesia" dengan sedikit teks lain.
    if len(compact) < 500 and COVER_PATTERN.search(compact):
        return True
    # Halaman hak cipta / tim penyusun / prakata.
    if len(FRONT_MATTER_MARKERS.findall(compact)) >= 2 or re.match(
        r"\s*(prakata|petunjuk\s+penggunaan\s+buku)\b", head, re.IGNORECASE
    ):
        return True
    if BACK_MATTER_HEADING.search(head):
        return True
    if len(CITATION.findall(text)) >= 3:      # banyak entri sitasi -> daftar pustaka
        return True
    lines = [l for l in text.splitlines() if l.strip()]
    if lines and len(TOC_LINE.findall(text)) >= max(6, len(lines) // 2):  # daftar isi
        return True
    return False


@lru_cache(maxsize=16)
def build_index(book=None):

    data = load_knowledge()

    if book:

        data = [
            item for item in data
            if item["sumber"] == book
        ]

    data = [item for item in data if not is_non_material(item)]

    if not data:
        return None, []

    corpus = [
        tokenize(item["teks"])
        for item in data
    ]

    bm25 = BM25Okapi(corpus)

    return bm25, data


@lru_cache(maxsize=256)
def _cached_search_knowledge(
    question,
    book=None,
    top_k=TOP_K
):

    bm25, data = build_index(book)

    if bm25 is None:
        return []

    query = tokenize(question)

    if not query:
        return []

    scores = bm25.get_scores(query)

    # Pertanyaan "apa itu X" / "pengertian X": utamakan halaman yang
    # berisi kalimat definisi, misalnya "X adalah ..." atau "disebut X".
    if DEFINITION_QUESTION.search(question):
        scores = scores.copy()
        for index in np.argsort(scores)[::-1][:20]:
            text = str(data[int(index)]["teks"]).lower()
            for word in query:
                if len(word) < 4:
                    continue
                if re.search(
                    rf"\b{re.escape(word)}\w*\s+(adalah|merupakan|yaitu|ialah|artinya)\b"
                    rf"|\b(disebut|dinamakan|dikenal sebagai)\s+(dengan\s+)?(\w+\s+)?{re.escape(word)}",
                    text
                ):
                    scores[index] *= DEFINITION_BOOST
                    break

    ranking = np.argsort(scores)[::-1]

    results = []

    for index in ranking:

        score = float(scores[index])

        if score < MIN_SCORE:
            continue

        item = data[int(index)].copy()

        item["score"] = round(score, 4)

        results.append(item)

        if len(results) >= top_k:
            break

    return results


def create_context(results):

    context = []

    for i, item in enumerate(results, 1):

        context.append(
            f"[Sumber {i}]\n"
            f"Buku: {item['judul_buku']}\n"
            f"Halaman PDF: {item['halaman_pdf']}\n"
            f"Materi: {item['teks']}"
        )

    return "\n\n".join(context)


def get_references(results):

    references = []
    seen = set()

    for item in results:

        key = (
            item["sumber"],
            item["halaman_pdf"]
        )

        if key in seen:
            continue

        references.append({
            "buku": item["judul_buku"],
            "file": item["sumber"],
            "halaman_buku": item["halaman_buku"],
            "halaman_pdf": item["halaman_pdf"]
        })

        seen.add(key)

    return references




def search_knowledge(question, book=None, top_k=TOP_K):

    normalized = " ".join(
        str(question).lower().split()
    )

    if not normalized:
        return []

    results = _cached_search_knowledge(
        normalized,
        book,
        int(top_k)
    )

    # Return a copy to protect cached data.
    return [item.copy() for item in results]


def get_cache_status():

    return {
        "knowledge": load_knowledge.cache_info(),
        "index": build_index.cache_info(),
        "search": _cached_search_knowledge.cache_info()
    }


def clear_retrieval_cache():

    _cached_search_knowledge.cache_clear()
    build_index.cache_clear()
    load_knowledge.cache_clear()

