import json
import random
from pathlib import Path

# Lokasi dataset
BASE_DIR = Path(__file__).parent
DATA_PATH = BASE_DIR / "data" / "bank_soal.json"


# 1. Membaca dataset
#    Hasil dibaca sekali lalu disimpan di memori. File dibaca ulang
#    hanya jika bank_soal.json berubah (waktu modifikasinya berbeda).
_CACHE = {"mtime": None, "data": None}


def load_questions():
    mtime = DATA_PATH.stat().st_mtime_ns
    if _CACHE["mtime"] != mtime:
        with open(DATA_PATH, "r", encoding="utf-8") as file:
            _CACHE["data"] = json.load(file)
        _CACHE["mtime"] = mtime
    return _CACHE["data"]


# 2. Mengambil daftar topik
def get_topics(data):
    return sorted({
        q["topik"] for q in data
    })


# 3. Mengambil soal berdasarkan topik dan level
def get_question(data, topic, level, used_ids):

    available = [
        q for q in data
        if q["topik"] == topic
        and q["id"] not in used_ids
    ]

    if not available:
        return None

    distance = min(
        abs(q["level"] - level)
        for q in available
    )

    selected = [
        q for q in available
        if abs(q["level"] - level) == distance
    ]

    return random.choice(selected)


# 4. Normalisasi jawaban siswa
def normalize_answer(user_answer, question):

    answer = user_answer.strip().lower()

    for key, value in question["pilihan"].items():

        valid_answers = [
            key.lower(),
            key.lower() + ".",
            key.lower() + ")",
            value.strip().lower(),
            f"{key.lower()}. {value.strip().lower()}"
        ]

        if answer in valid_answers:
            return key

    return None


# 5. Memeriksa jawaban
def check_answer(user_answer, question):

    answer = normalize_answer(
        user_answer, question
    )

    if answer is None:
        return None

    return answer == question["jawaban"]


# 6. Menghitung skor
def calculate_score(score, is_correct):

    if is_correct:
        return score + 10

    return score


# 7. Menghitung akurasi
def calculate_accuracy(correct, total):

    if total == 0:
        return 0

    return (correct / total) * 100