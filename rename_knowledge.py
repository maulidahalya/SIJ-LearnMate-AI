import json
from pathlib import Path

path = Path("data/knowledge_base.json")

BOOK_NAMES = {
    "BS_INFORMATIKA_VII.pdf": "Informatika Kelas VII",
    "informatika kelas 8.pdf": "Informatika Kelas VIII",
    "Matematika kelas 1 rev 26_27.pdf": "Matematika Kelas I"
}

with open(path, encoding="utf-8") as file:
    data = json.load(file)

for item in data:

    source = item["sumber"]

    item["judul_buku"] = BOOK_NAMES.get(
        source,
        Path(source).stem.replace("_", " ")
    )

with open(path, "w", encoding="utf-8") as file:

    json.dump(
        data,
        file,
        ensure_ascii=False,
        indent=2
    )

print("Nama buku berhasil diperbarui.")

for name in sorted({
    item["judul_buku"] for item in data
}):
    print("-", name)

