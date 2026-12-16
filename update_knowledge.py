import json
import re
import pymupdf
import unicodedata

from pathlib import Path
from collections import Counter

BASE_DIR = Path(__file__).resolve().parent

SOURCE_DIR = BASE_DIR / "sources"
DATA_DIR = BASE_DIR / "data"

KNOWLEDGE_PATH = DATA_DIR / "knowledge_base.json"

CHUNK_SIZE = 180
CHUNK_OVERLAP = 30


# ==========================================
# NORMALISASI NAMA BUKU
# ==========================================

def get_book_title(filename):

    stem = Path(filename).stem.lower()

    match = re.search(
        r"kelas\s*(\d+)",
        stem
    )

    levels = {
        1: "I",
        2: "II",
        3: "III",
        4: "IV",
        5: "V",
        6: "VI",
        7: "VII",
        8: "VIII",
        9: "IX",
        10: "X",
        11: "XI",
        12: "XII"
    }

    level = (
        levels.get(
            int(match.group(1)),
            match.group(1)
        )
        if match else ""
    )

    if "informatika_vii" in stem:
        return "Informatika Kelas VII"

    if "informatika" in stem:
        return f"Informatika Kelas {level}".strip()

    if "b.arab" in stem or "bahasa arab" in stem:
        return f"Bahasa Arab Kelas {level}".strip()

    if "bindo" in stem or "bahasa indonesia" in stem:
        return f"Bahasa Indonesia Kelas {level}".strip()

    if "matematika" in stem:
        return f"Matematika Kelas {level}".strip()

    if "pjok" in stem:
        return f"PJOK Kelas {level}".strip()

    return Path(filename).stem.replace("_", " ")


# ==========================================
# PEMBERSIHAN TEKS PDF
# ==========================================

def clean_text(text):

    replacements = {
        "昀椀": "fi",
        "昀氀": "fl",
        "ﬁ": "fi",
        "ﬂ": "fl",
        "ﬀ": "ff",
        "ﬃ": "ffi",
        "ﬄ": "ffl"
    }

    for old, new in replacements.items():
        text = text.replace(old, new)

    text = unicodedata.normalize(
        "NFKC",
        text
    )

    text = re.sub(
        r"\s+",
        " ",
        text
    ).strip()

    return text


# ==========================================
# MEMBACA KNOWLEDGE SEBELUMNYA
# ==========================================

with open(
    KNOWLEDGE_PATH,
    encoding="utf-8"
) as file:

    knowledge = json.load(file)

if not isinstance(knowledge, list):
    raise ValueError("Format knowledge tidak valid.")

old_count = len(knowledge)

existing_sources = {
    item["sumber"].casefold()
    for item in knowledge
}

next_id = max(
    (int(item["id"]) for item in knowledge),
    default=0
) + 1

pdf_files = sorted(
    SOURCE_DIR.glob("*.pdf")
)

if not pdf_files:
    raise SystemExit("Tidak ada buku PDF ditemukan.")

new_knowledge = []
processed_books = []
skipped_books = []
failed_books = []

print("=" * 60)
print("SIJ LEARNMATE AI - INCREMENTAL KNOWLEDGE UPDATE")
print("=" * 60)

print("Knowledge lama:", old_count)
print("Jumlah PDF tersedia:", len(pdf_files))


# ==========================================
# MENDETEKSI DAN MEMPROSES BUKU BARU
# ==========================================

for pdf_file in pdf_files:

    if pdf_file.name.casefold() in existing_sources:

        print("\n[SKIP]", pdf_file.name)
        print("Buku sudah ada dalam knowledge base.")

        skipped_books.append(pdf_file.name)

        continue

    print("\n" + "=" * 60)
    print("[NEW]", pdf_file.name)

    book_title = get_book_title(
        pdf_file.name
    )

    print("Judul buku:", book_title)

    page_count = 0
    total_pages = 0
    book_chunks = []

    try:

        with pymupdf.open(pdf_file) as document:

            total_pages = len(document)

            print(
                "Jumlah halaman PDF:",
                total_pages
            )

            for index, page in enumerate(document):

                pdf_page = index + 1

                raw_text = page.get_text(
                    "text",
                    sort=True
                )

                text = clean_text(raw_text)

                if not text:
                    continue

                page_count += 1

                words = text.split()

                step = (
                    CHUNK_SIZE
                    - CHUNK_OVERLAP
                )

                for start in range(
                    0,
                    len(words),
                    step
                ):

                    chunk = " ".join(
                        words[
                            start:start + CHUNK_SIZE
                        ]
                    )

                    if not chunk.strip():
                        continue

                    book_chunks.append({

                        "judul_buku": book_title,

                        "sumber": pdf_file.name,

                        "halaman_buku": None,

                        "halaman_pdf": pdf_page,

                        "teks": chunk

                    })

                    if (
                        start + CHUNK_SIZE
                        >= len(words)
                    ):
                        break

        if not book_chunks:

            print(
                "[WARNING] Tidak ada teks "
                "yang berhasil diekstrak."
            )

            failed_books.append(
                pdf_file.name
            )

            continue

        for item in book_chunks:

            item["id"] = next_id

            new_knowledge.append(item)

            next_id += 1

        processed_books.append(
            book_title
        )

        print(
            "Halaman berisi teks:",
            page_count,
            "/",
            total_pages
        )

        print(
            "Knowledge baru:",
            len(book_chunks)
        )

    except Exception as error:

        print("[ERROR]", error)

        failed_books.append(
            pdf_file.name
        )


# ==========================================
# MENGGABUNGKAN KNOWLEDGE
# ==========================================

if new_knowledge:

    knowledge.extend(new_knowledge)

    temporary_path = (
        KNOWLEDGE_PATH.with_suffix(".tmp")
    )

    with open(
        temporary_path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            knowledge,
            file,
            ensure_ascii=False,
            indent=2
        )

    temporary_path.replace(
        KNOWLEDGE_PATH
    )


# ==========================================
# VALIDASI DAN RINGKASAN
# ==========================================

with open(
    KNOWLEDGE_PATH,
    encoding="utf-8"
) as file:

    final_data = json.load(file)

ids = [
    item["id"]
    for item in final_data
]

if len(ids) != len(set(ids)):
    raise ValueError("Ditemukan ID knowledge ganda.")

summary = Counter(
    item["judul_buku"]
    for item in final_data
)

print("\n" + "=" * 60)
print("HASIL UPDATE KNOWLEDGE BASE")
print("=" * 60)

print("Knowledge lama :", old_count)
print("Knowledge baru :", len(new_knowledge))
print("Total knowledge:", len(final_data))

print("Buku baru berhasil:", len(processed_books))
print("Buku lama dilewati:", len(skipped_books))
print("Buku gagal       :", len(failed_books))

print(
    "Total sumber:",
    len({
        item["sumber"]
        for item in final_data
    })
)

print("\nDAFTAR KNOWLEDGE:")

for title, total in sorted(summary.items()):

    print(f"- {title}: {total} potongan")

if failed_books:

    print("\nBUKU YANG GAGAL:")

    for name in failed_books:
        print("-", name)

print("\nLokasi:", KNOWLEDGE_PATH)

print("=" * 60)

if failed_books:
    raise SystemExit(
        "Update sebagian selesai. Periksa buku gagal."
    )

if new_knowledge:
    print("UPDATE KNOWLEDGE BERHASIL")
else:
    print("Tidak ada buku baru yang perlu ditambahkan.")

