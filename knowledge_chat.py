import json
import requests
import re

from knowledge_retrieval import search_knowledge
from interactive_chat import prepare_chat
from intent_engine import detect_intent, get_direct_response
from chat_personality import build_system_prompt
from conversation_manager import resolve_context
from subject_catalog import identify_book, get_subject_catalog

MODEL = "qwen3:1.7b"
OLLAMA_URL = "http://127.0.0.1:11434/api/chat"

REFUSAL = (
    "Maaf, materi pendukung belum ditemukan "
    "dalam buku yang dipilih."
)

GREETINGS = {
    "halo", "hai", "hi", "hello", "hei",
    "selamat pagi", "selamat siang",
    "selamat sore", "selamat malam"
}


def normalize(text):
    return text.lower().strip(" .!?")


def clean_response(answer):

    # Menghapus bagian referensi buatan AI
    answer = re.split(
        r"(?im)^\s*(?:\*\*)?(?:sumber|referensi|daftar pustaka)(?:\s+buku)?(?:\*\*)?\s*[:：]",
        answer,
        maxsplit=1
    )[0]

    # Menghapus kode sumber
    answer = re.sub(
        r"\[S\d+\]",
        "",
        answer
    )

    # Menghapus pemisah berlebihan
    answer = re.sub(
        r"(?m)^\s*---+\s*$",
        "",
        answer
    )

    answer = re.sub(
        r"\n{3,}",
        "\n\n",
        answer
    )

    return answer.strip()


def tidy_excerpt(text):
    """Membersihkan teks hasil ekstraksi PDF (kata dobel, footer halaman)."""
    text = re.sub(r"\s+", " ", str(text)).strip()
    # "PendidikanPendidikan Jasmani,Jasmani," -> "Pendidikan Jasmani,"
    text = re.sub(r"\b([A-Z][a-z]{2,}[,.]?)\1", r"\1", text)
    # Footer buku, mis. "168 Pendidikan Jasmani, Olahraga, dan Kesehatan untuk SD/MI Kelas III"
    text = re.sub(
        r"\s*\d{1,3}\s+Pendidikan Jasmani.*?Kelas\s+[IVX]+\b.*$", "", text
    )
    text = re.sub(r"\s*\d{1,3}\s+[A-Z][\w ,]{5,80}untuk\s+SD.*$", "", text)
    return text.strip()


def general_ai_reply(answer, results):
    """Jawaban AI yang tidak didukung kutipan buku: tetap ditampilkan, tapi diberi label."""
    item = results[0]
    page = item.get("halaman_buku")
    label = f"Halaman {page}" if page is not None else f"Halaman PDF {item['halaman_pdf']}"
    return (
        answer
        + "\n\n> ⚠️ **Catatan:** penjelasan ini disusun AI tanpa menandai kutipan dari buku, "
        "jadi isinya belum dicocokkan dengan buku pilihanmu. Bandingkan dengan bagian buku "
        "di bawah ini, dan tanyakan juga ke gurumu untuk memastikan."
        + "\n\n_Bagian buku terdekat yang ditemukan: "
        + item["judul_buku"] + " - " + label + "._"
    )


def book_fallback(results, reason=""):
    item = results[0]
    excerpt = tidy_excerpt(item["teks"])[:650]
    page = item.get("halaman_buku")
    page_label = f"Halaman {page}" if page is not None else f"Halaman PDF {item['halaman_pdf']}"
    note = f"\n\n> ⚠️ {reason}" if reason else ""
    return ("Aku belum bisa menyusun penjelasan AI saat ini. Berikut potongan materi yang ditemukan; relevansinya masih perlu kamu periksa."
            + note + "\n\n"
            + excerpt + "…\n\n**Referensi buku:**\n\n" + item["judul_buku"] + " - " + page_label)


def fast_book_reply(results, query):
    """Return an extract, not an AI-generated explanation."""
    item = results[0]
    text = tidy_excerpt(item["teks"])
    words = set(re.findall(r"\w+", query.lower())) - {
        "apa", "itu", "aku", "kamu", "yang", "dan", "di", "dari",
        "kasih", "berikan", "contoh", "dong", "jelaskan", "lebih", "sederhana", "lain"
    }
    sentences = re.split(r"(?<=[.!?])\s+", text)
    def relevance(sentence):
        tokens = set(re.findall(r"\w+", sentence.lower()))
        return len(words & tokens)
    best = max(range(len(sentences)), key=lambda i: relevance(sentences[i]))
    # Keep the best sentence and nearby supporting context in source order.
    if re.search(r"\bcontoh\b", query.lower()):
        candidates = [i for i, s in enumerate(sentences) if "contoh" in s.lower() and relevance(s) > 0]
        if candidates:
            best = max(candidates, key=lambda i: relevance(sentences[i]))
    excerpt = " ".join(sentences[best:best+2])
    if len(excerpt) > 650:
        excerpt = excerpt[:650].rsplit(" ", 1)[0] + "…"
    page = item.get("halaman_buku")
    label = f"Halaman {page}" if page is not None else f"Halaman PDF {item['halaman_pdf']}"
    return ("Aku menemukan potongan materi berikut dari buku pilihanmu. "
            "Periksa apakah bagian ini sesuai dengan pertanyaanmu ya.\n\n"
            + excerpt + "\n\n**Referensi buku:**\n\n"
            + item["judul_buku"] + " - " + label
            + "\n\n_Materi dari buku (BM25)._")


# OBROLAN NATURAL (tanpa pencarian buku)

CHAT_INTENTS = {"greeting", "smalltalk", "identity", "gratitude", "farewell", "motivation"}

# Intent yang cukup dijawab instan tanpa menunggu AI.
INSTANT_INTENTS = {"greeting", "identity", "gratitude", "farewell"}

# Prompt pendek = jawaban jauh lebih cepat di CPU.
CHAT_SYSTEM = """Kamu LearnMate, program AI teman belajar siswa {jenjang} kelas {kelas} di Sekolah Indonesia Jeddah.
Kamu adalah program AI: kamu tidak makan, tidak sekolah, dan tidak punya kegiatan pribadi. Jangan mengarang cerita tentang dirimu.
Sebut dirimu "aku" dan panggil siswa "kamu". Pakai bahasa Indonesia yang santai dan sopan, 1-3 kalimat pendek.
Tanggapi isi pesan atau perasaan siswa dengan empati, lalu jika cocok ajak belajar {mapel}.
Jangan menjelaskan materi pelajaran jika tidak diminta. Boleh satu emoji."""


# MENYALAKAN OLLAMA OTOMATIS

import os
import shutil
import subprocess
import time

OLLAMA_BASE = "http://127.0.0.1:11434"


def ollama_is_running():
    try:
        return requests.get(OLLAMA_BASE + "/api/tags", timeout=2).ok
    except requests.RequestException:
        return False


def find_ollama():
    """Mencari ollama.exe: di PATH atau di lokasi instalasi bawaan Windows."""
    found = shutil.which("ollama")
    if found:
        return found
    candidates = [
        os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs", "Ollama", "ollama.exe"),
        os.path.join(os.environ.get("ProgramFiles", ""), "Ollama", "ollama.exe"),
    ]
    return next((c for c in candidates if c and os.path.isfile(c)), None)


def ensure_ollama_running(wait_seconds=30):
    """
    Menyalakan 'ollama serve' di latar belakang jika belum berjalan.
    Mengembalikan (berhasil: bool, pesan: str).
    """
    if ollama_is_running():
        return True, "Ollama sudah berjalan."

    exe = find_ollama()
    if not exe:
        return False, "Ollama belum terinstal. Install dengan: winget install -e --id Ollama.Ollama"

    flags = 0
    if os.name == "nt":
        flags = subprocess.CREATE_NO_WINDOW | subprocess.DETACHED_PROCESS
    try:
        subprocess.Popen(
            [exe, "serve"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            stdin=subprocess.DEVNULL,
            creationflags=flags,
            close_fds=True,
        )
    except OSError as error:
        return False, f"Ollama gagal dinyalakan: {error}"

    deadline = time.time() + wait_seconds
    while time.time() < deadline:
        if ollama_is_running():
            return True, "Ollama berhasil dinyalakan."
        time.sleep(1)
    return False, "Ollama dinyalakan tetapi belum siap. Coba muat ulang halaman."


def model_is_available():
    try:
        tags = requests.get(OLLAMA_BASE + "/api/tags", timeout=5).json()
    except (requests.RequestException, ValueError):
        return False
    names = {m.get("name", "") for m in tags.get("models", [])}
    return MODEL in names or any(n.startswith(MODEL + ":") for n in names)


def warm_up_model():
    """Memuat Qwen3 ke memori sejak awal supaya pesan pertama tidak lambat."""
    try:
        requests.post(
            "http://127.0.0.1:11434/api/generate",
            json={"model": MODEL, "keep_alive": -1},
            timeout=120
        )
    except requests.RequestException as error:
        print("Warm-up gagal:", error)

# Contoh singkat agar model kecil meniru gaya yang diinginkan.
CHAT_EXAMPLES = [
    {"role": "user", "content": "apa kabar?"},
    {"role": "assistant", "content": "Aku baik, terima kasih sudah bertanya! 😊 Kamu sendiri bagaimana hari ini?"},
    {"role": "user", "content": "aku ngantuk"},
    {"role": "assistant", "content": "Wah, kalau ngantuk coba minum air atau istirahat sebentar dulu ya. Nanti kalau sudah segar, kita lanjut belajar pelan-pelan."},
]


def _history_messages(history, limit=6):
    messages = []
    for item in history[-limit:]:
        role = item.get("role")
        if role not in ("user", "assistant"):
            continue
        content = str(item.get("content", "")).split("**Referensi buku:**")[0]
        content = content.split("\n\n_Materi dari buku")[0].strip()
        if content:
            messages.append({"role": role, "content": content[:300]})
    return messages


def natural_chat(message, intent, info, history, on_update=None):
    """Balasan obrolan ringan langsung dari Qwen3, dengan cadangan jawaban siap pakai."""
    fallback = get_direct_response(intent) or "Aku di sini! Ada yang ingin kamu pelajari hari ini?"
    if "kabar" in message.lower():
        fallback = "Aku baik, terima kasih sudah bertanya! 😊 Kamu sendiri bagaimana? Kalau sudah siap, kita lanjut belajar ya."

    if intent in INSTANT_INTENTS:
        return fallback

    system_prompt = CHAT_SYSTEM.format(
        jenjang=info.get("jenjang", "SMP") or "SMP",
        kelas=info.get("kelas_roman", ""),
        mapel=info.get("mapel", "pelajaran")
    )

    messages = [{"role": "system", "content": system_prompt}]
    messages += _history_messages(history, limit=4)
    messages.append({"role": "user", "content": message + " /no_think"})

    payload = {
        "model": MODEL,
        "messages": messages,
        "stream": True,
        "keep_alive": -1,
        "think": False,
        "options": {
            "temperature": 0.6,
            "top_p": 0.9,
            "num_ctx": 1024,
            "num_predict": 80,
            "repeat_penalty": 1.15
        }
    }

    answer = ""
    try:
        with requests.post(OLLAMA_URL, json=payload, stream=True, timeout=(5, 90)) as response:
            response.raise_for_status()
            for line in response.iter_lines(chunk_size=1):
                if not line:
                    continue
                chunk = json.loads(line)
                if chunk.get("error"):
                    raise ValueError(chunk["error"])
                answer += chunk.get("message", {}).get("content", "")
                visible = re.sub(r"(?s)<think>.*?(</think>|$)", "", answer).strip()
                if on_update and visible:
                    on_update(visible + " ▌")
                if chunk.get("done"):
                    break
    except (requests.RequestException, ValueError, KeyError) as error:
        print("Ollama chat error:", error)
        if isinstance(error, requests.ConnectionError):
            ensure_ollama_running()
        return fallback

    answer = re.sub(r"(?s)<think>.*?</think>", "", answer)
    answer = clean_response(answer)
    return answer or fallback


def ask_knowledge(message, book, history=None, fast_mode=True, on_update=None):

    message = message.strip()
    history = history or []

    normalized = normalize(message)
    info = next((x for x in get_subject_catalog() if x["file"] == book), None)
    info = info or identify_book(book, book) or {}

    # Sapaan dan obrolan ringan dijawab natural oleh AI, tanpa mencari di buku.
    intent = detect_intent(message)
    if intent in CHAT_INTENTS:
        return natural_chat(message, intent, info, history, on_update)

    previous_question, followup, query = resolve_context(message, history)
    if re.fullmatch(r"(?:halo|hai|hi|hello|hei)[, ]+learnmate[.!? ]*", normalized):
        message = "Halo"
    plan = prepare_chat(message, jenjang=info.get("jenjang", ""),
                        kelas=info.get("kelas_roman", ""), mapel=info.get("mapel", "Materi buku"),
                        previous_question=previous_question)
    if plan["route"] != "knowledge":
        return plan["direct_response"] or "Ada materi yang ingin kamu pelajari?"
    if followup and not previous_question:
        return "Boleh! Materi apa yang ingin kamu bahas dulu?"

    # MENCARI KNOWLEDGE

    results = search_knowledge(
        query,
        book=book,
        top_k=2
    )

    if not results:
        return REFUSAL

    if fast_mode:
        return fast_book_reply(results, query)

    preview = fast_book_reply(results, query).split("\n\n_Materi dari buku (BM25)._")[0]
    if on_update:
        on_update(preview + "\n\n_Menyiapkan penjelasan AI..._")

    context = "\n\n".join(
        f"[S{i}]\n{item['teks'][:700]}"
        for i, item in enumerate(results, 1)
    )

    # INSTRUKSI MODEL

    system_prompt = """
Kamu adalah LearnMate, teman belajar siswa.

ATURAN WAJIB:

- Jawab dalam bahasa Indonesia sederhana.
- Jawab langsung dan jangan berulang.
- Maksimal tiga kalimat pendek.
- Gunakan hanya materi sumber yang diberikan.
- Jika diminta contoh, berikan contoh saja.
- Jangan mengulang definisi sebelumnya.
- Jangan membuat bagian Sumber atau Referensi.
- Jangan menuliskan nomor halaman.
- Jangan mengarang informasi.
- Untuk pertanyaan pengertian/definisi, pakai kalimat definisi
  dari sumber hampir apa adanya; jangan menebak definisi.
- Jika sumber hanya berisi contoh tanpa definisi, sebutkan
  contohnya saja dan katakan definisinya tidak ada di kutipan.
- Tambahkan kode sumber [S1], [S2], atau [S3]
  pada informasi yang didukung sumber.
- Jika memberi contoh sendiri, nyatakan
  bahwa contoh tersebut bersifat ilustratif.
- Jika materi tidak mendukung jawaban,
  tulis MATERI_TIDAK_DITEMUKAN.

Referensi buku akan dibuat oleh sistem Python.
"""

    system_prompt = plan["system_prompt"] + "\n\n" + system_prompt

    messages = [{
        "role": "system",
        "content": system_prompt
    }]

    # RIWAYAT PERCAKAPAN

    for item in history[-4:]:

        role = item.get("role")

        if role not in ["user", "assistant"]:
            continue

        content = str(item["content"])

        if role == "assistant":

            content = content.split(
                "**Referensi buku:**"
            )[0]

        messages.append({
            "role": role,
            "content": content[:300]
        })

    messages.append({
        "role": "user",
        "content": (
            "MATERI SUMBER:\n"
            + context
            + "\n\nPERTANYAAN SISWA:\n"
            + message
            + ("\nTopik rujukan: " + previous_question if followup and previous_question else "")
        )
    })

    payload = {
        "model": MODEL,
        "messages": messages,
        "stream": True,
        "keep_alive": -1,
        "think": False,
        "options": {
            "temperature": 0.3,
            "num_ctx": 2560,
            "num_predict": 160,
            "repeat_penalty": 1.15
        }
    }

    try:

        raw_answer = ""
        completed = False
        with requests.post(
            OLLAMA_URL, json=payload, stream=True, timeout=(5, 150)
        ) as response:
            response.raise_for_status()
            for line in response.iter_lines(chunk_size=1):
                if not line:
                    continue
                chunk = json.loads(line)
                if chunk.get("error"):
                    raise ValueError(chunk["error"])
                raw_answer += chunk.get("message", {}).get("content", "")
                if on_update and raw_answer and "MATERI_TIDAK_DITEMUKAN" not in raw_answer:
                    # Hold unfinished words and citation markers until the next token.
                    partial = raw_answer.rsplit(None, 1)[0] if len(raw_answer.split()) > 1 else ""
                    partial = re.sub(r"\[S\d*$|\[$", "", partial)
                    visible = clean_response(partial)
                    if visible and not visible.startswith("MATERI_"):
                        on_update(preview + "\n\n**Penjelasan AI (sementara):**\n\n" + visible + " ▌")
                if chunk.get("done"):
                    completed = True
                    break
        raw_answer = raw_answer.strip()
        if not completed:
            return book_fallback(results, "Jawaban AI terputus sebelum selesai. Coba tanyakan lagi.")

        if not raw_answer:
            return book_fallback(results, "AI tidak mengirim jawaban. Coba tanyakan lagi.")

        if "MATERI_TIDAK_DITEMUKAN" in raw_answer:
            return ("Hmm, bagian buku yang kutemukan sepertinya kurang cocok untuk pertanyaan ini, "
                    "jadi aku tidak mau mengarang penjelasan. Coba tanyakan dengan kata kunci materi "
                    "yang lebih spesifik, misalnya nama bab atau istilahnya ya. 🙂")

        # Pisahkan jawaban dari referensi buatan AI
        answer_body = re.split(
            r"(?im)^\s*(?:\*\*)?(?:sumber|referensi|daftar pustaka)(?:\s+buku)?(?:\*\*)?\s*[:：]",
            raw_answer,
            maxsplit=1
        )[0]

        # Identifikasi sumber pada isi jawaban
        source_ids = re.findall(
            r"\[S(\d+)\]",
            answer_body
        )

        valid_ids = []

        for source_id in source_ids:

            number = int(source_id)

            if (
                1 <= number <= len(results)
                and number not in valid_ids
            ):
                valid_ids.append(number)

        answer = clean_response(answer_body)

        if not answer:
            return REFUSAL

        if not valid_ids:
            return general_ai_reply(answer, results)

        # REFERENSI RESMI DARI METADATA

        references = []
        seen = set()

        for number in valid_ids:

            item = results[number - 1]

            key = (
                item["sumber"],
                item["halaman_pdf"]
            )

            if key in seen:
                continue

            seen.add(key)

            title = item["judul_buku"]
            printed = item.get("halaman_buku")
            pdf = item["halaman_pdf"]

            if printed is not None:

                reference = (
                    f"{title} - "
                    f"Halaman {printed}"
                    ""
                )

            else:

                reference = (
                    f"{title} - Halaman PDF {pdf}"
                )

            references.append(reference)

        return (
            answer
            + "\n\n---\n"
            + "**Referensi buku:**\n\n"
            + "\n\n".join(references)
        )

    except (
        requests.RequestException,
        KeyError,
        ValueError
    ) as error:

        print("Ollama error:", error)

        if isinstance(error, requests.ConnectionError) and "Read timed out" not in str(error):
            started, _ = ensure_ollama_running()
            reason = ("AI baru saja dinyalakan ulang. Tanyakan lagi dalam beberapa detik ya."
                      if started else
                      "AI (Ollama) tidak bisa dinyalakan otomatis. Pastikan Ollama sudah terinstal.")
        elif isinstance(error, requests.Timeout) or "timed out" in str(error).lower():
            reason = ("AI terlalu lama merespons (model mungkin sedang dimuat ke memori). "
                      "Tunggu sebentar lalu tanyakan lagi; pertanyaan berikutnya biasanya jauh lebih cepat.")
        else:
            reason = f"Terjadi kesalahan pada AI: {error}"

        return book_fallback(results, reason)
