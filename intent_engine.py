import re
import random

INTENT_PATTERNS = {
    "identity": [
        r"siapa kamu",
        r"kamu siapa",
        r"siapa namamu",
        r"nama kamu",
        r"apa itu learnmate"
    ],
    "confusion": [
        r"tidak paham",
        r"belum paham",
        r"gak paham",
        r"ga paham",
        r"nggak ngerti",
        r"bingung",
        r"susah banget",
        r"terlalu sulit"
    ],
    "simplify": [
        r"lebih sederhana",
        r"lebih gampang",
        r"bahasa sederhana",
        r"jelaskan ulang",
        r"jelaskan lagi",
        r"lebih mudah"
    ],
    "example": [
        r"contoh lain",
        r"kasih contoh",
        r"berikan contoh",
        r"contohnya",
        r"contoh dong",
        r"contoh tambahan"
    ],
    "quiz": [
        r"latihan soal",
        r"coba latihan",
        r"mau latihan",
        r"mau kuis",
        r"kasih soal",
        r"berikan soal",
        r"tes pemahaman"
    ],
    "hint": [
        r"petunjuk",
        r"\bhint\b",
        r"beri bantuan",
        r"bantu jawab"
    ],
    "motivation": [
        r"capek",
        r"cape",
        r"lelah",
        r"malas belajar",
        r"males belajar",
        r"mau menyerah",
        r"tidak semangat"
    ],
    "gratitude": [
        r"^(terima kasih|makasih|thanks|thx)[!. ]*$"
    ],
    "farewell": [
        r"^(dadah|bye|sampai jumpa|selamat tinggal)[!. ]*$"
    ],
    "smalltalk": [
        r"\bkabar(mu|nya)?\b",
        r"\blagi (apa|ngapain)\b",
        r"\bsedang apa\b",
        r"\bkamu (bisa apa|suka apa|lagi apa|baik)\b",
        r"\bsiapa yang (buat|membuat|bikin|menciptakan) kamu\b",
        r"\bkamu (pintar|hebat|keren|lucu|asik|seru)\b",
        r"\b(bosan|bosen|gabut)\b",
        r"^(aku|saya) (lagi |sedang |merasa |agak |sangat )?(lapar|haus|ngantuk|mengantuk|sedih|senang|bahagia|sakit|pusing|kesal|marah|takut|kangen|rindu|sendirian|kesepian)\b",
        r"^(aku|saya) (tidak|belum) punya\b",
        r"^(aku|saya) (mau|ingin) (makan|minum|tidur|main|pulang|istirahat)\b",
        r"^(oke|ok|okay|sip|siap|baik|mantap|keren|wah|wow|iya|ya|aku baik|baik baik saja)[!.? ]*$",
        r"^(ha){2,}h?[!. ]*$|^(wk){2,}w?[!. ]*$|^(he){2,}[!. ]*$"
    ],
    "greeting": [
        r"^(halo|hai|hello|hi|hei|assalamualaikum)[!. ]*$",
        r"^selamat (pagi|siang|sore|malam)[!. ]*$"
    ]
}

# Ejaan santai yang sering diketik siswa, diseragamkan sebelum dicocokkan.
SLANG = {
    r"\b(hay|hey|haii+|hallo|helo)\b": "hai",
    r"\b(gimana|gmn|bgmn|gmana)\b": "bagaimana",
    r"\b(makasi|makasih|mksh|thx|thanks)\b": "makasih",
    r"\b(gak|ga|nggak|ngga|enggak|tdk)\b": "tidak",
    r"\b(aja)\b": "saja",
    r"\bassalamu'?alaikum( wr\.? ?wb\.?)?\b": "assalamualaikum",
}

GREETING_PREFIX = re.compile(
    r"^(halo|hai|hello|hi|hei|assalamualaikum|selamat (pagi|siang|sore|malam))"
    r"\b[,!.\s]*(learnmate)?[,!.\s]*"
)


def normalize_text(message):
    text = " ".join(str(message).lower().split())
    for pattern, replacement in SLANG.items():
        text = re.sub(pattern, replacement, text)
    return text.strip()

RESPONSES = {
    "greeting": [
        "Halo! Aku LearnMate, teman belajarmu. Hari ini mau belajar apa?",
        "Hai! Senang bisa menemani kamu belajar. Ada materi yang ingin kamu bahas?",
        "Halo! Yuk, kita belajar bersama. Mau mulai dari mana?"
    ],
    "identity": [
        "Aku LearnMate, asisten belajar AI yang siap membantu kamu memahami materi dan berlatih soal."
    ],
    "confusion": [
        "Tidak apa-apa kalau belum paham. Bagian mana yang membuat kamu bingung?"
    ],
    "motivation": [
        "Belajar memang terkadang melelahkan. Kamu boleh beristirahat sebentar, lalu kita lanjutkan pelan-pelan.",
        "Kamu tidak harus memahami semuanya sekaligus. Kita bisa mulai dari materi yang mudah."
    ],
    "gratitude": [
        "Sama-sama! Semangat belajarnya ya!",
        "Dengan senang hati! Kalau ada yang ingin ditanyakan lagi, aku siap membantu."
    ],
    "farewell": [
        "Sampai jumpa! Semoga belajarmu menyenangkan hari ini."
    ],
    "smalltalk": [
        "Aku baik, terima kasih sudah bertanya! 😊 Kamu sendiri bagaimana? Kalau sudah siap, kita bisa lanjut belajar.",
        "Seru juga ngobrol sama kamu! Ngomong-ngomong, ada materi yang ingin kita bahas hari ini?",
        "Siap! Kalau ada bagian materi yang ingin kamu pahami, tanya saja ya."
    ]
}


def detect_intent(message):
    text = normalize_text(message)

    # "Hai, bagaimana kabarmu?" -> sapaan dibuang, sisanya dinilai.
    # "Halo, apa itu data mentah?" -> tetap dianggap pertanyaan materi.
    rest = GREETING_PREFIX.sub("", text).strip(" ,.!?")
    if not rest:
        return "greeting"
    text = rest

    for intent, patterns in INTENT_PATTERNS.items():
        for pattern in patterns:
            if re.search(pattern, text):
                return intent

    # Curhat atau pernyataan pendek tentang diri sendiri ("aku lapar",
    # "aku tidak punya uang") bukan pertanyaan materi: jangan dicari di buku.
    question_words = r"\b(apa|apakah|bagaimana|mengapa|kenapa|jelaskan|contoh|berapa|siapa|dimana|kapan|maksud|arti|fungsi|cara|perbedaan|beda)\b"
    if (
        re.match(r"^(aku|saya|gue|gw)\b", text)
        and "?" not in text
        and not re.search(question_words, text)
        and len(text.split()) <= 8
    ):
        return "smalltalk"

    return "material"


def get_direct_response(intent):
    responses = RESPONSES.get(intent)

    if responses:
        return random.choice(responses)

    return None


def analyze_message(message):
    intent = detect_intent(message)

    return {
        "message": message,
        "intent": intent,
        "direct_response": get_direct_response(intent),
        "requires_knowledge": intent in [
            "material",
            "confusion",
            "example",
            "simplify"
        ],
        "requires_quiz": intent in ["quiz", "hint"]
    }


if __name__ == "__main__":

    test_messages = [
        "Halo",
        "Apa kabar?",
        "Kamu siapa?",
        "Apa itu data mentah?",
        "Aku masih bingung",
        "Kasih contoh lain dong",
        "Jelaskan lebih sederhana",
        "Aku mau latihan soal",
        "Kasih aku petunjuk",
        "Aku capek belajar",
        "Terima kasih",
        "Sampai jumpa",
        "Halo, apa itu data mentah?",
        "hay bagaimana kabarmu?",
        "hai learnmate, lagi apa?",
        "gimana kabarnya?",
        "wkwkwk",
        "oke",
        "aku bosen"
    ]

    for message in test_messages:
        result = analyze_message(message)

        print("-" * 60)
        print("Pesan   :", result["message"])
        print("Intent  :", result["intent"])
        print("Respons :", result["direct_response"])

    print("-" * 60)
    print("INTENT ENGINE BERHASIL DIJALANKAN")

