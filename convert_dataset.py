import pandas as pd
import json
from pathlib import Path

BASE_DIR = Path(__file__).parent

excel_path = BASE_DIR / "data" / "bank_soal.xlsx"
json_path = BASE_DIR / "data" / "bank_soal.json"

df = pd.read_excel(excel_path, sheet_name="Bank Soal")
df = df.dropna(how="all")

bank_soal = []

for index, row in df.iterrows():
    soal = {
        "id": str(row["id"]).strip(),
        "kelas": int(row["kelas"]),
        "mapel": str(row["mapel"]).strip(),
        "bab": int(row["bab"]),
        "topik": str(row["topik"]).strip(),
        "subtopik": str(row["subtopik"]).strip(),
        "level": int(row["level"]),
        "pertanyaan": str(row["pertanyaan"]).strip(),
        "pilihan": {
            "A": str(row["pilihan_a"]).strip(),
            "B": str(row["pilihan_b"]).strip(),
            "C": str(row["pilihan_c"]).strip(),
            "D": str(row["pilihan_d"]).strip()
        },
        "jawaban": str(row["jawaban"]).strip().upper(),
        "petunjuk": str(row["petunjuk"]).strip(),
        "pembahasan": str(row["pembahasan"]).strip(),
        "sumber": str(row["sumber"]).strip(),
        "halaman_buku": int(row["halaman_buku"]),
        "halaman_pdf": int(row["halaman_pdf"])
    }

    bank_soal.append(soal)

with open(json_path, "w", encoding="utf-8") as file:
    json.dump(bank_soal, file, ensure_ascii=False, indent=2)

print("Konversi dataset berhasil!")
print("Jumlah soal:", len(bank_soal))
print("Lokasi file:", json_path)