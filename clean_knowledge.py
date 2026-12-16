import json
import re
import unicodedata
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "knowledge_base.json"

with open(DATA_PATH, encoding="utf-8") as file:
    data = json.load(file)

replacements = {
    "昀椀": "fi",
    "昀氀": "fl",
    "ﬁ": "fi",
    "ﬂ": "fl",
    "ﬀ": "ff",
    "ﬃ": "ffi",
    "ﬄ": "ffl"
}

cleaned_count = 0

# Pemetaan halaman yang didukung
# oleh contoh hasil pemeriksaan.
PAGE_MAP = {
    "informatika kelas 8.pdf": {
        19: 3,
        20: 4,
        38: 22,
        70: 54
    }
}

for item in data:

    original = item["teks"]
    text = original

    for old, new in replacements.items():
        text = text.replace(old, new)

    text = unicodedata.normalize("NFKC", text)

    text = re.sub(r"\s+", " ", text).strip()

    item["teks"] = text

    if original != text:
        cleaned_count += 1

    source = item["sumber"]
    pdf_page = item["halaman_pdf"]

    page_mapping = PAGE_MAP.get(source, {})

    if pdf_page in page_mapping:
        item["halaman_buku"] = page_mapping[pdf_page]

with open(DATA_PATH, "w", encoding="utf-8") as file:
    json.dump(
        data,
        file,
        ensure_ascii=False,
        indent=2
    )

print("=" * 55)
print("KNOWLEDGE BASE CLEANING")
print("=" * 55)

print("Total knowledge:", len(data))
print("Potongan yang dibersihkan:", cleaned_count)

print("\nMetadata halaman yang tersedia:")

for source, mapping in PAGE_MAP.items():

    print("\nBuku:", source)

    for pdf_page, book_page in mapping.items():
        print(
            "PDF:", pdf_page,
            "| Halaman buku:", book_page
        )

print("\nPembersihan knowledge selesai.")
print("=" * 55)

