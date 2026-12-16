import requests

MODEL = "qwen3:1.7b"
OLLAMA_URL = "http://localhost:11434/api/chat"


def generate_response(message, context=""):

    system_prompt = """
    Kamu adalah LearnMate AI, teman belajar siswa
    Informatika kelas VIII Kurikulum Merdeka.

    Aturan:
    1. Gunakan bahasa Indonesia yang sederhana.
    2. Bersikap ramah, santai, dan mendukung.
    3. Berikan respons maksimal 3 kalimat.
    4. Fokus pada kegiatan pembelajaran.
    5. Jangan mengarang sumber atau halaman buku.
    6. Gunakan konteks materi yang diberikan.
    7. Jangan membocorkan kunci jawaban kuis.
    8. Jika konteks tidak mencukupi, katakan bahwa
       materi belum tersedia.
    9. Jangan mengubah skor atau level siswa.
    """

    payload = {
        "model": MODEL,
        "messages": [
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": (
                    f"Konteks materi:\n{context}\n\n"
                    f"Pesan siswa:\n{message}"
                )
            }
        ],
        "think": False,
        "stream": False,
        "options": {
            "temperature": 0.3,
            "num_ctx": 2048,
            "num_predict": 150
        }
    }

    try:

        response = requests.post(
            OLLAMA_URL,
            json=payload,
            timeout=120
        )

        response.raise_for_status()

        result = response.json()

        answer = result["message"]["content"].strip()

        return answer or "Ayo lanjutkan latihanmu!"

    except (requests.RequestException, KeyError, ValueError):

        return (
            "Fitur percakapan AI belum tersedia. "
            "Kamu tetap bisa melanjutkan kuis."
        )


if __name__ == "__main__":

    print("SIJ LearnMate AI - Chatbot Test")

    while True:

        message = input("\nKamu: ")

        if message.lower() == "exit":
            break

        response = generate_response(
            message,
            context=(
                "Topik pembelajaran Informatika "
                "kelas VIII: Analisis Data."
            )
        )

        print("LearnMate:", response)