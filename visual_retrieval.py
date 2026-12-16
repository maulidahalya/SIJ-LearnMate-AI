"""
SIJ LearnMate AI
PDF Visual Knowledge Retrieval
Universitas Airlangga 2026
"""

import hashlib
from pathlib import Path

import pymupdf


BASE_DIR = Path(__file__).resolve().parent

SOURCE_DIR = BASE_DIR / "sources"

CACHE_DIR = BASE_DIR / "assets" / "book_images"

CACHE_DIR.mkdir(parents=True, exist_ok=True)


def find_pdf(source):

    filename = Path(str(source)).name

    if not filename.lower().endswith(".pdf"):
        filename += ".pdf"

    matches = [
        path for path in SOURCE_DIR.rglob("*")
        if path.is_file()
        and path.suffix.lower() == ".pdf"
        and path.name.casefold() == filename.casefold()
    ]

    if len(matches) != 1:
        return None

    return matches[0]


def cache_key(pdf_path, page_number):

    info = pdf_path.stat()

    value = (
        f"{pdf_path.resolve()}|"
        f"{info.st_size}|"
        f"{info.st_mtime_ns}|"
        f"{page_number}|v1"
    )

    return hashlib.sha256(
        value.encode("utf-8")
    ).hexdigest()[:20]


def validate_page(document, halaman_pdf):

    number = int(halaman_pdf)

    if number < 1 or number > len(document):

        raise ValueError(
            f"Halaman PDF {number} tidak tersedia."
        )

    return number - 1


def render_book_page(source, halaman_pdf):

    pdf_path = find_pdf(source)

    if pdf_path is None:
        return None

    with pymupdf.open(pdf_path) as document:

        page_index = validate_page(
            document, halaman_pdf
        )

        key = cache_key(pdf_path, halaman_pdf)

        output = CACHE_DIR / f"{key}_page.png"

        if output.exists() and output.stat().st_size > 0:
            return str(output)

        page = document[page_index]

        pixmap = page.get_pixmap(
            matrix=pymupdf.Matrix(1.7, 1.7),
            alpha=False
        )

        pixmap.save(str(output))

    return str(output)


# SOROTAN BAGIAN RELEVAN

import re
from collections import Counter

HIGHLIGHT_STOPWORDS = {
    "yang", "dan", "di", "ke", "dari", "dengan", "untuk", "adalah", "ini", "itu",
    "pada", "atau", "aku", "kamu", "kita", "kalian", "dalam", "juga", "akan",
    "bisa", "dapat", "seperti", "sebagai", "contoh", "buku", "halaman", "materi",
    "referensi", "berikut", "potongan", "periksa", "apakah", "bagian", "sesuai",
    "pertanyaanmu", "menemukan", "pilihanmu", "latihan", "bersama", "mau", "ada",
    "tentang", "lebih", "lanjut", "ingin", "pelajari", "kelas", "pdf", "bm25",
}


import unicodedata

# Harakat, tanda Quran dan tatwil Arab (dihapus agar kata dengan/tanpa harakat cocok).
ARABIC_MARKS = re.compile(r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED\u0640]")
ARABIC_WORD = re.compile(r"^[\u0621-\u064A\u0671-\u06D3]+$")
WORD_PATTERN = re.compile(r"[a-zA-Z\u00C0-\u024F]+|[\u0621-\u064A\u0671-\u06D3]+")


def normalize_word(word):
    """Huruf kecil + bentuk Arab standar (NFKC mengubah bentuk presentasi PDF ke huruf dasar)."""
    word = unicodedata.normalize("NFKC", str(word)).lower()
    word = ARABIC_MARKS.sub("", word)
    return "".join(WORD_PATTERN.findall(word))


def highlight_keywords(text):
    """Kata kunci dari jawaban (tanpa blok referensi) untuk dicari di halaman.
    Mendukung huruf Latin dan Arab."""
    body = str(text).split("**Referensi buku:**")[0]
    body = ARABIC_MARKS.sub("", unicodedata.normalize("NFKC", body).lower())
    keywords = set()
    for w in WORD_PATTERN.findall(body):
        minimum = 3 if ARABIC_WORD.match(w) else 4   # kata Arab umumnya lebih pendek
        if len(w) >= minimum and w not in HIGHLIGHT_STOPWORDS:
            keywords.add(w)
    return keywords


def find_relevant_region(page, keywords, gap=60):
    """
    Mencari area halaman yang paling banyak memuat kata kunci jawaban.
    Kata yang muncul di seluruh halaman diberi bobot kecil,
    kata yang khas (mis. berjalan, berlari) diberi bobot besar.
    Mengembalikan (Rect area, [Rect kata], judul bagian) atau None.
    """
    words = page.get_text("words")  # x0, y0, x1, y1, kata, blok, baris, no
    if not words or not keywords:
        return None

    def clean(w):
        return normalize_word(w)

    counts = Counter(clean(w[4]) for w in words)
    hits = [w for w in words if clean(w[4]) in keywords]
    if not hits:
        return None

    # Kelompokkan kata yang letaknya berdekatan secara vertikal.
    hits.sort(key=lambda w: w[1])
    groups, current = [], [hits[0]]
    for w in hits[1:]:
        if w[1] - current[-1][3] <= gap:
            current.append(w)
        else:
            groups.append(current)
            current = [w]
    groups.append(current)

    def score(group):
        distinct = {clean(w[4]) for w in group}
        return sum(1.0 / counts[k] for k in distinct)

    best = max(groups, key=score)
    rects = [pymupdf.Rect(w[:4]) for w in best]
    area = pymupdf.Rect(rects[0])
    for r in rects[1:]:
        area |= r

    # Cari judul bagian tepat di atas area (baris pendek, maks 80 pt di atasnya).
    heading = ""
    lines = {}
    for w in words:
        lines.setdefault((w[5], w[6]), []).append(w)
    above = []
    for line in lines.values():
        y1 = max(w[3] for w in line)
        text = " ".join(w[4] for w in sorted(line, key=lambda w: w[0]))
        if area.y0 - 80 <= y1 <= area.y0 + 20 and 2 <= len(text) <= 60:
            above.append((y1, text, line))
    if above:
        strictly_above = [x for x in above if x[0] <= area.y0 + 2]
        pool = strictly_above or above
        y1, heading, line = min(pool, key=lambda x: abs(x[0] - area.y0))
        for w in line:
            area |= pymupdf.Rect(w[:4])

    return area, rects, heading



ARABIC_LETTER = re.compile(r"[\u0621-\u064A\u0671-\u06D3]")


def arabic_letters(text):
    """Hanya huruf Arab dasar, tanpa harakat, tatwil, spasi dan tanda baca."""
    text = ARABIC_MARKS.sub("", unicodedata.normalize("NFKC", str(text)))
    return "".join(ARABIC_LETTER.findall(text))


def _grams(text, n=4):
    return {text[i:i + n] for i in range(len(text) - n + 1)}


def find_arabic_region(page, answer_text, gap=60, min_shared=2):
    """
    Cadangan untuk halaman Arab yang lapisan teksnya terpecah
    (mis. "المفردات" tersimpan sebagai "ال م ف ر د ات").
    Potongan dalam satu baris digabung, harakat dibuang, lalu baris
    dicocokkan dengan jawaban memakai rangkaian 4 huruf (4-gram).
    """
    answer = arabic_letters(str(answer_text).split("**Referensi buku:**")[0])
    if len(answer) < 6:
        return None
    answer_grams = _grams(answer)

    words = page.get_text("words")
    lines = {}
    for w in words:
        lines.setdefault((w[5], w[6]), []).append(w)

    line_info = []
    for line in lines.values():
        stored = sorted(line, key=lambda w: w[7])               # urutan tersimpan
        joined = arabic_letters("".join(w[4] for w in stored))
        joined_rev = arabic_letters("".join(w[4] for w in reversed(stored)))
        grams = _grams(joined) | _grams(joined_rev)
        if grams:
            line_info.append((line, grams))
    if not line_info:
        return None

    df = Counter(g for _, grams in line_info for g in grams)
    hits = []
    for line, grams in line_info:
        shared = grams & answer_grams
        if len(shared) >= min_shared:
            score = sum(1.0 / df[g] for g in shared)
            y0 = min(w[1] for w in line)
            y1 = max(w[3] for w in line)
            hits.append((y0, y1, score, line))
    if not hits:
        return None

    hits.sort(key=lambda h: h[0])
    groups, current = [], [hits[0]]
    for h in hits[1:]:
        if h[0] - current[-1][1] <= gap:
            current.append(h)
        else:
            groups.append(current)
            current = [h]
    groups.append(current)
    best = max(groups, key=lambda g: sum(h[2] for h in g))

    rects = [pymupdf.Rect(w[:4]) for h in best for w in h[3]]
    area = pymupdf.Rect(rects[0])
    for r in rects[1:]:
        area |= r
    return area, rects, ""


def render_highlighted_page(source, halaman_pdf, answer_text):
    """
    Membuat dua gambar:
    - crop : potongan bagian halaman yang relevan (diperbesar)
    - page : halaman utuh dengan kotak sorotan
    Mengembalikan dict atau None jika tidak ada bagian yang cocok.
    """
    pdf_path = find_pdf(source)
    if pdf_path is None:
        return None

    keywords = highlight_keywords(answer_text)

    with pymupdf.open(pdf_path) as document:
        page = document[validate_page(document, halaman_pdf)]
        found = find_relevant_region(page, keywords) if keywords else None
        if not found:
            # Halaman Arab dengan teks terpecah: cocokkan per baris.
            found = find_arabic_region(page, answer_text)
        if not found:
            return None
        area, rects, heading = found

        tag = hashlib.sha256(
            str(answer_text).split("**Referensi buku:**")[0].encode("utf-8")
        ).hexdigest()[:10]
        key = cache_key(pdf_path, halaman_pdf) + "_" + tag
        crop_path = CACHE_DIR / f"{key}_crop_v3.png"
        page_path = CACHE_DIR / f"{key}_marked_v3.png"

        # Perluas area: gambar ilustrasi biasanya ada di bawah/samping label.
        # Lebar penuh halaman supaya teks tidak terpotong di kanan/kiri.
        clip = pymupdf.Rect(
            page.rect.x0, area.y0 - 15, page.rect.x1, area.y1 + 110
        ) & page.rect

        if not crop_path.exists():
            page.get_pixmap(
                matrix=pymupdf.Matrix(2.2, 2.2), clip=clip, alpha=False
            ).save(str(crop_path))

        if not page_path.exists():
            shape = page.new_shape()
            shape.draw_rect(clip)
            shape.finish(color=(0.92, 0.35, 0.05), width=3)
            for r in rects:
                shape.draw_rect(r + (-2, -2, 2, 2))
                shape.finish(color=None, fill=(1, 0.85, 0.1), fill_opacity=0.35)
            shape.commit()
            page.get_pixmap(
                matrix=pymupdf.Matrix(1.7, 1.7), alpha=False
            ).save(str(page_path))
            # Dokumen tidak disimpan, jadi file PDF asli tidak berubah.

    return {
        "crop": str(crop_path),
        "page": str(page_path),
        "heading": heading,
    }


def extract_page_images(
    source,
    halaman_pdf,
    max_images=4
):

    pdf_path = find_pdf(source)

    if pdf_path is None:
        return []

    results = []

    with pymupdf.open(pdf_path) as document:

        page_index = validate_page(
            document, halaman_pdf
        )

        page = document[page_index]

        key = cache_key(pdf_path, halaman_pdf)

        candidates = []

        seen = set()

        for image in page.get_images(full=True):

            xref = image[0]

            if xref in seen:
                continue

            seen.add(xref)

            width = image[2]
            height = image[3]

            # Abaikan gambar berukuran sangat kecil.
            if width < 150 or height < 100:
                continue

            candidates.append(
                (width * height, xref)
            )

        candidates.sort(reverse=True)

        for _, xref in candidates[:max_images]:

            try:

                image_data = document.extract_image(xref)

                extension = image_data["ext"]

                output = CACHE_DIR / (
                    f"{key}_image_{xref}.{extension}"
                )

                if not output.exists():

                    output.write_bytes(
                        image_data["image"]
                    )

                results.append(str(output))

            except Exception as error:

                print(
                    "Gambar tidak dapat diekstrak:",
                    error
                )

    return results


def get_visual_content(metadata):

    source = metadata.get("sumber")

    halaman_pdf = metadata.get("halaman_pdf")

    if not source or halaman_pdf is None:

        return {
            "status": False,
            "images": [],
            "page_image": None,
            "message": "Metadata sumber belum lengkap."
        }

    try:

        page_image = render_book_page(
            source,
            halaman_pdf
        )

        images = extract_page_images(
            source,
            halaman_pdf
        )

        return {
            "status": page_image is not None,
            "sumber": source,
            "judul_buku": metadata.get("judul_buku"),
            "halaman_buku": metadata.get("halaman_buku"),
            "halaman_pdf": halaman_pdf,
            "images": images,
            "page_image": page_image
        }

    except Exception as error:

        return {
            "status": False,
            "images": [],
            "page_image": None,
            "message": str(error)
        }


if __name__ == "__main__":

    import time
    import json

    knowledge_path = (
        BASE_DIR / "data" / "knowledge_base.json"
    )

    knowledge = json.loads(
        knowledge_path.read_text(
            encoding="utf-8-sig"
        )
    )

    matches = [
        item for item in knowledge
        if Path(str(item.get("sumber", ""))).name.casefold()
        == "informatika kelas 8.pdf"
        and str(item.get("halaman_pdf")) == "19"
    ]

    if not matches:

        raise SystemExit(
            "Metadata Informatika VIII PDF halaman 19 "
            "tidak ditemukan."
        )

    metadata = matches[0]

    start = time.perf_counter()

    result = get_visual_content(metadata)

    duration = time.perf_counter() - start

    print("=" * 60)
    print("TEST PDF VISUAL RETRIEVAL")
    print("=" * 60)

    print("Status       :", result["status"])
    print("Sumber       :", metadata.get("sumber"))
    print("Judul buku   :", metadata.get("judul_buku"))
    print("Halaman buku :", metadata.get("halaman_buku"))
    print("Halaman PDF  :", metadata.get("halaman_pdf"))
    print("Jumlah gambar:", len(result["images"]))
    print("Gambar halaman:", result["page_image"])
    print("Waktu proses :", round(duration, 3), "detik")

    for image in result["images"]:
        print("Gambar:", image)

    if not result["status"]:
        raise SystemExit(
            result.get("message", "PDF tidak ditemukan.")
        )

    print("=" * 60)
    print("VISUAL RETRIEVAL BERHASIL")

