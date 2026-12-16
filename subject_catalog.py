import re
from pathlib import Path

from knowledge_retrieval import load_knowledge


ROMAN = {
    "I": 1,
    "II": 2,
    "III": 3,
    "IV": 4,
    "V": 5,
    "VI": 6,
    "VII": 7,
    "VIII": 8,
    "IX": 9,
    "X": 10,
    "XI": 11,
    "XII": 12
}

NUMBER_TO_ROMAN = {
    number: roman
    for roman, number in ROMAN.items()
}


def identify_book(filename, title):

    text = (
        title + " " + Path(filename).stem
    ).lower()

    subject = None

    if "informatika" in text:
        subject = "Informatika"

    elif (
        "bahasa arab" in text
        or "b.arab" in text
    ):
        subject = "Bahasa Arab"

    elif (
        "bahasa indonesia" in text
        or "bindo" in text
    ):
        subject = "Bahasa Indonesia"

    elif "matematika" in text:
        subject = "Matematika"

    elif "pjok" in text:
        subject = "PJOK"

    if subject is None:
        return None

    grade = None

    match = re.search(
        r"kelas\s+(\d+|[ivx]+)\b",
        text
    )

    if match:

        value = match.group(1)

        grade = (
            int(value)
            if value.isdigit()
            else ROMAN.get(value.upper())
        )

    elif "informatika_vii" in text:
        grade = 7

    if grade not in range(1, 13):
        return None

    if grade <= 6:
        school = "SD"

    elif grade <= 9:
        school = "SMP"

    else:
        school = "SMA"

    return {
        "file": filename,
        "judul": title,
        "jenjang": school,
        "kelas": grade,
        "kelas_roman": NUMBER_TO_ROMAN[grade],
        "mapel": subject
    }


def get_subject_catalog():

    books = {}

    for item in load_knowledge():

        filename = item["sumber"]

        if filename in books:
            continue

        info = identify_book(
            filename,
            item["judul_buku"]
        )

        if info:
            books[filename] = info

    return list(books.values())


def get_learning_instruction(book):

    for item in get_subject_catalog():

        if item["file"] != book:
            continue

        subject = item["mapel"]
        grade = item["kelas"]

        base = (
            f"Soal untuk siswa {item['jenjang']} "
            f"kelas {grade}. "
            f"Mata pelajaran {subject}. "
            "Sesuaikan bahasa dan kompleksitas "
            "dengan jenjang siswa. "
        )

        instructions = {

            "Informatika": (
                "Fokus pada konsep informatika, "
                "pemahaman data, algoritma, "
                "dan penerapan teknologi "
                "sesuai materi sumber."
            ),

            "Bahasa Arab": (
                "Gunakan kosakata dan kalimat Arab "
                "yang benar-benar tersedia "
                "dalam sumber. "
                "Gunakan penjelasan Indonesia "
                "yang mudah dipahami. "
                "Jangan mengarang arti kosakata."
            ),

            "Bahasa Indonesia": (
                "Fokus pada kosakata, pemahaman "
                "bacaan, penggunaan kalimat, "
                "dan keterampilan berbahasa "
                "sesuai sumber."
            ),

            "Matematika": (
                "Gunakan bilangan dan konsep "
                "sesuai tingkat kelas. "
                "Pastikan perhitungan benar. "
                "Hindari soal yang bergantung "
                "pada gambar yang tidak terbaca."
            ),

            "PJOK": (
                "Fokus pada konsep gerak, "
                "aktivitas jasmani, kesehatan, "
                "dan keselamatan sesuai sumber."
            )
        }

        return base + instructions.get(
            subject, ""
        )

    return (
        "Buat soal sesuai materi "
        "dan tingkat kelas dalam buku."
    )


if __name__ == "__main__":

    catalog = get_subject_catalog()

    print("=" * 55)
    print("KATALOG MATA PELAJARAN SIJ LEARNMATE AI")
    print("=" * 55)

    for item in sorted(
        catalog,
        key=lambda x: (
            x["kelas"],
            x["mapel"]
        )
    ):

        print(
            item["jenjang"],
            "| Kelas", item["kelas_roman"],
            "|", item["mapel"]
        )

    print("\nTotal buku teridentifikasi:", len(catalog))

