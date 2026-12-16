import pymupdf
import json
import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
SOURCE_DIR = BASE_DIR / "sources"
DATA_DIR = BASE_DIR / "data"

DATA_DIR.mkdir(exist_ok=True)

OUTPUT = DATA_DIR / "knowledge_base.json"

CHUNK_SIZE = 180
CHUNK_OVERLAP = 30

knowledge = []
book_summary = []

pdf_files = sorted(SOURCE_DIR.glob("*.pdf"))

if not pdf_files:
    raise SystemExit("Buku PDF tidak ditemukan.")

print("=" * 55)
print("SIJ LEARNMATE AI - KNOWLEDGE BASE")
print("=" * 55)

print("Jumlah buku PDF:", len(pdf_files))

for pdf_file in pdf_files:
    print("-", pdf_file.name)

# EKSTRAKSI SELURUH BUKU

for pdf_file in pdf_files:

    print("\n" + "=" * 55)
    print("Memproses:", pdf_file.name)
    print("=" * 55)

    chunk_count = 0
    page_count = 0

    with pymupdf.open(pdf_file) as document:

        print("Jumlah halaman PDF:", len(document))

        for index, page in enumerate(document):

            pdf_page = index + 1

            text = page.get_text(
                "text",
                sort=True
            )

            text = re.sub(
                r"\s+", " ", text
            ).strip()

            if not text:
                continue

            page_count += 1

            words = text.split()
            step = CHUNK_SIZE - CHUNK_OVERLAP

            for start in range(0, len(words), step):

                chunk = " ".join(
                    words[start:start + CHUNK_SIZE]
                )

                if not chunk.strip():
                    continue

                knowledge.append({
                    "id": len(knowledge) + 1,
                    "judul_buku": pdf_file.stem,
                    "sumber": pdf_file.name,
                    "halaman_buku": None,
                    "halaman_pdf": pdf_page,
                    "teks": chunk
                })

                chunk_count += 1

                if start + CHUNK_SIZE >= len(words):
                    break

    book_summary.append({
        "buku": pdf_file.name,
        "halaman": page_count,
        "chunks": chunk_count
    })

    print("Halaman berhasil diekstrak:", page_count)
    print("Jumlah potongan materi:", chunk_count)

# MENYIMPAN KNOWLEDGE BASE

if not knowledge:
    raise SystemExit("Tidak ada teks yang berhasil diekstrak.")

with open(OUTPUT, "w", encoding="utf-8") as file:

    json.dump(
        knowledge,
        file,
        ensure_ascii=False,
        indent=2
    )

# RINGKASAN HASIL EKSTRAKSI

print("\n" + "=" * 55)
print("HASIL EKSTRAKSI KNOWLEDGE BASE")
print("=" * 55)

for book in book_summary:

    print("\nBuku:", book["buku"])
    print("Halaman:", book["halaman"])
    print("Knowledge:", book["chunks"])

print("\nTotal buku:", len(pdf_files))
print("Total knowledge:", len(knowledge))
print("Lokasi file:", OUTPUT)

print("=" * 55)

