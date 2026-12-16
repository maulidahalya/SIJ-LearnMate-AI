"""
Uji perbandingan jawaban DENGAN dan TANPA RAG - SIJ LearnMate AI.

Model, opsi generasi, dan pertanyaan sama untuk kedua kondisi:
  - DENGAN RAG  : jalur aplikasi asli -> safe_knowledge_call(ask_knowledge, ..., fast_mode=False)
                  (BM25 top-2 dari buku terpilih + Qwen3 + validasi referensi)
  - TANPA RAG   : Qwen3 yang sama dipanggil langsung tanpa potongan buku.

Cara pakai (dari folder D:\\SIJ-LearnMate-AI-bersih, .venv aktif):
  python uji_rag_vs_tanpa_rag.py                 -> menjalankan 12 pertanyaan, membuat jawaban.csv
  python uji_rag_vs_tanpa_rag.py --rekap FILE    -> menghitung rekap dari CSV yang sudah dinilai

Hasil: evaluation\\uji_rag_[tanggal_jam]\\jawaban.csv (kolom skor kosong untuk dinilai manual).
"""

import argparse
import csv
import json
import statistics
import sys
import time
from datetime import datetime
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

INF8 = "informatika kelas 8.pdf"
INF7 = "BS_INFORMATIKA_VII.pdf"
PJOK = "Pjok kelas 2 26_27.pdf"
MTK1 = "Matematika kelas 1 rev 26_27.pdf"
BINDO = "Bindo kelas 2 rev 26_27.pdf"

# skenario: A = eksplisit di KB, B = gabungan beberapa bagian/dokumen,
#           C = tidak ada di KB, D = ambigu / konteks terbatas
# acuan    : halaman PDF yang diketahui memuat jawaban (kosong = dinilai manual)
QUESTIONS = [
    ("Q01", "A", INF8, "Apa itu data mentah?", "19"),
    ("Q02", "A", INF8, "Apa itu perangkat lunak atau software?", "209"),
    ("Q03", "A", PJOK, "Apa yang dimaksud gerak lokomotor?", "66"),
    ("Q04", "B", PJOK, "Apa perbedaan gerak lokomotor dan gerak nonlokomotor? Beri contoh masing-masing.", "66"),
    ("Q05", "B", INF8, "Sebutkan jenis-jenis perangkat lunak dan jelaskan hubungannya dengan perangkat keras.", ""),
    ("Q06", "B", INF8, "Bagaimana data mentah diolah sampai menjadi informasi?", ""),
    ("Q07", "C", MTK1, "Jelaskan rumus Pythagoras.", ""),
    ("Q08", "C", INF7, "Bagaimana cara melatih model random forest dengan Python?", ""),
    ("Q09", "C", BINDO, "Apa ibu kota Australia?", ""),
    ("Q10", "D", INF8, "Jelaskan itu lebih lanjut.", ""),
    ("Q11", "D", PJOK, "Apa contohnya?", ""),
    ("Q12", "D", INF8, "Bagaimana caranya?", ""),
]

SKENARIO = {
    "A": "Jawaban eksplisit di knowledge base",
    "B": "Menggabungkan beberapa bagian/dokumen",
    "C": "Jawaban tidak ada di knowledge base",
    "D": "Ambigu / konteks terbatas",
}

SCORE_COLS = [
    "retrieval_relevance",
    "correctness_rag", "relevance_rag", "faithfulness_rag",
    "correctness_tanpa", "relevance_tanpa", "faithfulness_tanpa",
]

NO_RAG_SYSTEM = (
    "Kamu adalah LearnMate, teman belajar siswa.\n"
    "- Jawab dalam bahasa Indonesia sederhana.\n"
    "- Jawab langsung dan jangan berulang.\n"
    "- Maksimal tiga kalimat pendek.\n"
    "- Jangan mengarang informasi."
)


def ask_without_rag(question):
    """Qwen3 yang sama, opsi generasi sama, tanpa materi sumber."""
    from knowledge_chat import MODEL, OLLAMA_URL
    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": NO_RAG_SYSTEM},
            {"role": "user", "content": "PERTANYAAN SISWA:\n" + question},
        ],
        "stream": False,
        "keep_alive": -1,
        "think": False,
        "options": {"temperature": 0.3, "num_ctx": 2560, "num_predict": 160, "repeat_penalty": 1.15},
    }
    r = requests.post(OLLAMA_URL, json=payload, timeout=(5, 150))
    r.raise_for_status()
    return r.json().get("message", {}).get("content", "").strip()


def ask_with_rag(question, book):
    """Jalur aplikasi asli: lapisan keamanan + ask_knowledge mode penjelasan AI."""
    from knowledge_chat import ask_knowledge
    from safety_engine import safe_knowledge_call
    return safe_knowledge_call(ask_knowledge, question, book, fast_mode=False, history=[])


def status_of(answer):
    if "**Referensi buku:**" in answer and "tanpa menandai kutipan" not in answer:
        return "BERSUMBER"
    if "tanpa menandai kutipan" in answer:
        return "AI_TANPA_KUTIPAN"
    if answer.startswith("Aku belum bisa menyusun") or "tidak mau mengarang" in answer or "MATERI_TIDAK" in answer:
        return "MENOLAK/FALLBACK"
    if "Materi apa yang ingin" in answer or "belum menemukan" in answer.lower() or "belum ditemukan" in answer.lower():
        return "MINTA_KLARIFIKASI/TIDAK_DITEMUKAN"
    return "LAIN"


def run():
    from knowledge_chat import ensure_ollama_running, model_is_available
    from knowledge_retrieval import search_knowledge

    if not ensure_ollama_running():
        sys.exit("Ollama tidak aktif. Jalankan JALANKAN_LEARNMATE.bat atau 'ollama serve' dahulu.")
    if not model_is_available():
        sys.exit("Model qwen3:1.7b belum ada. Jalankan: ollama pull qwen3:1.7b")

    out = ROOT / "evaluation" / ("uji_rag_" + datetime.now().strftime("%Y%m%d_%H%M%S"))
    out.mkdir(parents=True, exist_ok=True)

    print("Pemanasan model ...")
    ask_without_rag("Halo")

    rows = []
    for qid, sk, book, question, acuan in QUESTIONS:
        hits = search_knowledge(question, book=book, top_k=2)   # sama dengan aplikasi
        pages = [str(h["halaman_pdf"]) for h in hits]
        found = ("YA" if acuan and acuan in pages else "TIDAK" if acuan else "dinilai manual")

        t0 = time.perf_counter()
        try:
            rag = ask_with_rag(question, book)
        except Exception as e:                       # noqa: BLE001
            rag = f"ERROR: {e}"
        t_rag = time.perf_counter() - t0

        t0 = time.perf_counter()
        try:
            tanpa = ask_without_rag(question)
        except Exception as e:                       # noqa: BLE001
            tanpa = f"ERROR: {e}"
        t_tanpa = time.perf_counter() - t0

        row = {
            "id": qid, "skenario": sk, "buku": book, "pertanyaan": question,
            "acuan_halaman_pdf": acuan or "-",
            "retrieval_halaman_pdf": "; ".join(pages) or "-",
            "retrieval_skor": "; ".join(f"{h.get('score', 0):.2f}" for h in hits) or "-",
            "retrieval_cuplikan": " || ".join(" ".join(str(h["teks"]).split()[:40]) for h in hits) or "-",
            "acuan_ditemukan": found,
            "jawaban_rag": rag, "status_rag": status_of(rag), "detik_rag": round(t_rag, 2),
            "jawaban_tanpa_rag": tanpa, "detik_tanpa_rag": round(t_tanpa, 2),
        }
        row.update({c: "" for c in SCORE_COLS})
        rows.append(row)
        print(f"{qid} [{sk}] RAG {t_rag:5.1f}s {row['status_rag']:<22} | tanpa RAG {t_tanpa:5.1f}s | "
              f"halaman {row['retrieval_halaman_pdf']}")

    path = out / "jawaban.csv"
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    (out / "pertanyaan.json").write_text(json.dumps(QUESTIONS, ensure_ascii=False, indent=2), encoding="utf-8")
    print("\nSelesai. Nilai kolom skor (0/1/2) pada", path)
    print("Lalu jalankan: python uji_rag_vs_tanpa_rag.py --rekap", path)


def _num(v):
    try:
        return float(str(v).replace(",", "."))
    except ValueError:
        return None


def rekap(path):
    path = Path(path)
    with open(path, encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))

    aspects = [
        ("Answer Correctness", "correctness_rag", "correctness_tanpa"),
        ("Answer Relevance", "relevance_rag", "relevance_tanpa"),
        ("Faithfulness", "faithfulness_rag", "faithfulness_tanpa"),
        ("Retrieval Relevance", "retrieval_relevance", None),
    ]

    def mean(col, sk=None):
        vals = [_num(r[col]) for r in rows if (sk is None or r["skenario"] == sk)]
        vals = [v for v in vals if v is not None]
        return (round(statistics.mean(vals) / 2 * 100, 1), len(vals)) if vals else (None, 0)

    out_rows = []
    for name, rag_col, tanpa_col in aspects:
        for sk in [None, "A", "B", "C", "D"]:
            r_val, n = mean(rag_col, sk)
            t_val, _ = mean(tanpa_col, sk) if tanpa_col else (None, 0)
            out_rows.append({"aspek": name, "skenario": sk or "Semua", "n": n,
                             "dengan_rag_persen": r_val if r_val is not None else "-",
                             "tanpa_rag_persen": t_val if t_val is not None else "-"})

    res = path.with_name("rekap.csv")
    with open(res, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(out_rows[0].keys()))
        w.writeheader()
        w.writerows(out_rows)

    print(f"{'Aspek':22s} {'Skenario':8s} {'n':>3s} {'RAG %':>7s} {'Tanpa %':>8s}")
    for r in out_rows:
        print(f"{r['aspek']:22s} {r['skenario']:8s} {r['n']:>3} {str(r['dengan_rag_persen']):>7s} "
              f"{str(r['tanpa_rag_persen']):>8s}")

    status = {}
    for r in rows:
        status[r["status_rag"]] = status.get(r["status_rag"], 0) + 1
    t_rag = [float(r["detik_rag"]) for r in rows]
    t_tan = [float(r["detik_tanpa_rag"]) for r in rows]
    print("\nStatus jawaban RAG:", status)
    print(f"Median waktu: RAG {statistics.median(t_rag):.1f} s, tanpa RAG {statistics.median(t_tan):.1f} s")

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        overall = [r for r in out_rows if r["skenario"] == "Semua"]
        labels = [r["aspek"] for r in overall]
        rag_v = [r["dengan_rag_persen"] if r["dengan_rag_persen"] != "-" else 0 for r in overall]
        tan_v = [r["tanpa_rag_persen"] if r["tanpa_rag_persen"] != "-" else 0 for r in overall]
        x = range(len(labels))
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.bar([i - 0.2 for i in x], rag_v, 0.4, label="Dengan RAG", color="#1f4e79")
        ax.bar([i + 0.2 for i in x], tan_v, 0.4, label="Tanpa RAG", color="#c9a227")
        ax.set_xticks(list(x))
        ax.set_xticklabels(labels)
        ax.set_ylim(0, 100)
        ax.set_ylabel("Skor (% dari maksimum)")
        ax.legend(frameon=False)
        ax.spines[["top", "right"]].set_visible(False)
        fig.tight_layout()
        fig.savefig(path.with_name("grafik_rekap.png"), dpi=200)
        print("Grafik:", path.with_name("grafik_rekap.png"))
    except ImportError:
        print("matplotlib tidak terpasang; grafik dilewati (pip install matplotlib).")
    print("Rekap:", res)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--rekap", metavar="CSV", help="hitung rekap dari jawaban.csv yang sudah dinilai")
    a = ap.parse_args()
    rekap(a.rekap) if a.rekap else run()
