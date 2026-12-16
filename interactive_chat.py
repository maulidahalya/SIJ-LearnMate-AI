"""
SIJ LearnMate AI
Interactive Chat Integration
Universitas Airlangga 2026
"""

import re

from intent_engine import analyze_message

from chat_personality import (
    build_system_prompt,
    build_welcome_message,
    get_suggested_actions
)


DIRECT_INTENTS = {
    "greeting",
    "identity",
    "gratitude",
    "motivation",
    "farewell"
}


CONTEXTUAL_INTENTS = {
    "confusion",
    "example",
    "simplify"
}


def normalize_message(message):

    message = str(message).strip()

    return re.sub(r"\s+", " ", message)


def prepare_chat(
    message,
    jenjang="SMP",
    kelas="VIII",
    mapel="Informatika",
    topik="",
    previous_question=""
):

    message = normalize_message(message)

    result = analyze_message(message)

    intent = result["intent"]

    direct_response = result["direct_response"]

    system_prompt = build_system_prompt(
        jenjang=jenjang,
        kelas=kelas,
        mapel=mapel,
        intent=intent,
        topik=topik
    )

    query = message

    if intent in CONTEXTUAL_INTENTS:

        if previous_question:

            query = (
                previous_question
                + " "
                + message
            )

    response = {
        "message": message,
        "intent": intent,
        "route": "knowledge",
        "query": query,
        "system_prompt": system_prompt,
        "direct_response": None,
        "suggested_actions": get_suggested_actions(intent),
        "jenjang": jenjang,
        "kelas": kelas,
        "mapel": mapel,
        "topik": topik
    }

    if not message:

        response["route"] = "direct"

        response["direct_response"] = (
            "Ada materi yang ingin kamu tanyakan?"
        )

    elif intent in DIRECT_INTENTS:

        response["route"] = "direct"

        response["direct_response"] = direct_response

    elif intent == "confusion":

        if not previous_question and re.fullmatch(
            r"(aku\s+)?(masih\s+)?"
            r"(bingung|belum paham|tidak paham|gak paham|nggak ngerti)[.!?]*",
            message.lower()
        ):

            response["route"] = "direct"

            response["direct_response"] = (
                "Tidak apa-apa! Kita belajar pelan-pelan. "
                "Bagian mana yang membuat kamu bingung?"
            )

    elif intent == "quiz":

        response["route"] = "quiz"

        response["direct_response"] = (
            "Yuk, kita latihan! Kamu bisa membuka menu "
            "Latihan Adaptif untuk memilih soal."
        )

    elif intent == "hint":

        response["route"] = "hint"

        response["direct_response"] = (
            "Tentu! Soal atau bagian mana yang "
            "ingin kamu pahami?"
        )

    return response


def get_welcome(
    jenjang="",
    kelas="",
    mapel=""
):

    return build_welcome_message(
        jenjang,
        kelas,
        mapel
    )


if __name__ == "__main__":

    tests = [
        ("Halo", "direct"),
        ("Kamu siapa?", "direct"),
        ("Apa itu data mentah?", "knowledge"),
        ("Aku bingung tentang data mentah", "knowledge"),
        ("Kasih contoh lain", "knowledge"),
        ("Jelaskan lebih sederhana", "knowledge"),
        ("Aku mau latihan soal", "quiz"),
        ("Berikan petunjuk", "hint"),
        ("Aku capek belajar", "direct"),
        ("Terima kasih", "direct")
    ]

    passed = 0

    for message, expected in tests:

        result = prepare_chat(
            message=message,
            jenjang="SMP",
            kelas="VIII",
            mapel="Informatika",
            topik="Analisis Data",
            previous_question="Apa itu data mentah?"
        )

        success = result["route"] == expected

        if success:
            passed += 1

        print("=" * 60)
        print("Pesan    :", message)
        print("Intent   :", result["intent"])
        print("Route    :", result["route"])
        print("Query    :", result["query"])
        print("Respons  :", result["direct_response"])
        print("Status   :", "PASS" if success else "FAIL")

    print("=" * 60)

    print(f"Hasil pengujian: {passed}/{len(tests)}")

    if passed != len(tests):
        raise SystemExit(1)

    print("INTERACTIVE CHAT ENGINE BERHASIL")

