"""
Mengumpulkan file proyek SIJ LearnMate AI yang benar-benar dipakai
ke satu folder bersih, tanpa mengubah folder asli.

Cara pakai (dari folder proyek):
    cd /d D:\\SIJ-LearnMate-AI
    .venv\\Scripts\\activate
    python kumpulkan_proyek.py

Hasil:
  D:\\SIJ-LearnMate-AI-bersih       folder bersih siap pakai
  D:\\SIJ-LearnMate-AI-bersih.zip   paket untuk dikirim ke orang lain
"""

import ast
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TARGET = ROOT.parent / (ROOT.name + "-bersih")

# Titik awal aplikasi.
ENTRY_POINTS = ["app.py"]

# Folder pendukung yang disalin utuh (jika ada).
SUPPORT_DIRS = ["data", "sources", "assets", ".streamlit"]

# Subfolder yang dilewati (cache / bisa dibuat ulang otomatis).
SKIP_DIRS = {"__pycache__", "book_images", ".venv", ".git"}

# File pendukung yang disalin (jika ada).
SUPPORT_FILES = [
    "requirements_final.txt",
    "requirements_environment.txt",
    "README.md",
    "STABLE_VERSION.txt",
    "JALANKAN_LEARNMATE.bat",
]

GUIDE = """SIJ LEARNMATE AI - CARA MENJALANKAN
====================================

KEBUTUHAN
- Windows 10/11, internet (hanya untuk pemasangan pertama)
- RAM minimal 8 GB, ruang kosong sekitar 6 GB

LANGKAH
1. Ekstrak file ZIP ini ke folder yang namanya TANPA spasi,
   contoh: D:\\SIJ-LearnMate-AI
2. Klik dua kali: JALANKAN_LEARNMATE.bat
3. Pemakaian pertama akan memasang otomatis:
     - Python 3.13 (jika belum ada; setelah itu jalankan .bat sekali lagi)
     - library Python
     - Ollama (mesin AI lokal)
     - model AI qwen3:1.7b (sekitar 1,4 GB)
   Proses ini 10-30 menit tergantung internet.
4. Browser terbuka otomatis di http://localhost:8501
   Jangan tutup jendela hitam selama aplikasi dipakai.

PEMAKAIAN BERIKUTNYA
Cukup klik dua kali JALANKAN_LEARNMATE.bat.

JIKA ADA MASALAH
- "winget tidak dikenali": pasang Python 3.13 dari https://www.python.org
  (centang "Add python.exe to PATH") dan Ollama dari https://ollama.com/download,
  lalu jalankan .bat lagi.
- Penjelasan AI tidak muncul: tunggu 1-2 menit setelah aplikasi terbuka
  (model AI sedang dimuat), lalu tanyakan lagi.
- Ingin memasang ulang library: hapus folder .venv lalu jalankan .bat lagi.
"""

# Nama paket pip yang berbeda dari nama import-nya.
PIP_NAMES = {
    "pymupdf": "pymupdf",
    "fitz": "pymupdf",
    "streamlit_option_menu": "streamlit-option-menu",
    "rank_bm25": "rank-bm25",
    "sklearn": "scikit-learn",
    "PIL": "pillow",
    "cv2": "opencv-python",
    "yaml": "pyyaml",
    "dotenv": "python-dotenv",
    "docx": "python-docx",
}


def imported_names(path):
    """Semua nama modul tingkat atas yang di-import oleh sebuah file .py."""
    try:
        tree = ast.parse(path.read_text(encoding="utf-8-sig"), filename=str(path))
    except (SyntaxError, UnicodeDecodeError) as error:
        print(f"  ! Tidak bisa dibaca: {path.name} ({error})")
        return set()

    names = set()
    for node in ast.walk(tree):  # termasuk import di dalam fungsi
        if isinstance(node, ast.Import):
            for alias in node.names:
                names.add(alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            names.add(node.module.split(".")[0])
    return names


def local_module(name):
    """Path file lokal untuk nama modul, atau None jika bukan modul proyek."""
    file = ROOT / f"{name}.py"
    if file.is_file():
        return file
    package = ROOT / name / "__init__.py"
    if package.is_file():
        return package.parent
    return None


def trace_modules():
    used, third_party = {}, set()
    queue = [ROOT / name for name in ENTRY_POINTS if (ROOT / name).is_file()]
    seen = set()

    while queue:
        path = queue.pop()
        if path in seen:
            continue
        seen.add(path)
        used[path.stem if path.is_file() else path.name] = path

        source = path if path.is_file() else path / "__init__.py"
        for name in imported_names(source):
            local = local_module(name)
            if local is not None:
                queue.append(local)
            elif name not in sys.stdlib_module_names:
                third_party.add(name)

    return used, third_party


def copy_dir(src, dst):
    shutil.copytree(
        src, dst,
        ignore=lambda folder, items: [i for i in items if i in SKIP_DIRS],
        dirs_exist_ok=True,
    )


def main():
    if not (ROOT / "app.py").is_file():
        sys.exit(f"app.py tidak ditemukan di {ROOT}. Jalankan skrip ini dari folder proyek.")

    if TARGET.exists():
        answer = input(f"Folder {TARGET} sudah ada. Timpa? (y/n): ").strip().lower()
        if answer != "y":
            sys.exit("Dibatalkan.")
        shutil.rmtree(TARGET)
    TARGET.mkdir(parents=True)

    print(f"Menelusuri import dari {', '.join(ENTRY_POINTS)} ...")
    used, third_party = trace_modules()

    for name, path in sorted(used.items()):
        if path.is_file():
            shutil.copy2(path, TARGET / path.name)
        else:
            copy_dir(path, TARGET / path.name)
    print(f"  {len(used)} modul Python disalin.")

    copied_dirs = []
    for name in SUPPORT_DIRS:
        if (ROOT / name).is_dir():
            print(f"Menyalin folder {name}\\ ...")
            copy_dir(ROOT / name, TARGET / name)
            copied_dirs.append(name)

    copied_files = []
    for name in SUPPORT_FILES:
        if (ROOT / name).is_file():
            shutil.copy2(ROOT / name, TARGET / name)
            copied_files.append(name)

    # Daftar paket pihak ketiga yang benar-benar di-import, dengan versi
    # yang terpasang di komputer ini agar hasil di PC lain sama persis.
    from importlib import metadata
    try:
        dist_map = metadata.packages_distributions()
    except Exception:
        dist_map = {}

    packages = set()
    for name in third_party:
        dists = dist_map.get(name) or [PIP_NAMES.get(name, name)]
        for dist in dists:
            try:
                packages.add(f"{dist}=={metadata.version(dist)}")
            except metadata.PackageNotFoundError:
                packages.add(PIP_NAMES.get(name, name))
    packages = sorted(packages, key=str.lower)
    (TARGET / "requirements.txt").write_text("\n".join(packages) + "\n", encoding="utf-8")
    (TARGET / "CARA_MENJALANKAN.txt").write_text(GUIDE, encoding="utf-8")

    for launcher in ("JALANKAN_LEARNMATE.bat",):
        if not (TARGET / launcher).is_file():
            print(f"  ! {launcher} tidak ada di folder proyek. Simpan dulu file itu, lalu ulangi.")

    # File .py di folder asli yang TIDAK dipakai aplikasi.
    used_files = {p.name for p in used.values() if p.is_file()}
    unused = sorted(
        p.name for p in ROOT.glob("*.py")
        if p.name not in used_files and p.name != Path(__file__).name
    )

    report = [
        "LAPORAN PENGUMPULAN FILE PROYEK",
        "=" * 50,
        f"Sumber : {ROOT}",
        f"Tujuan : {TARGET}",
        "",
        f"MODUL PYTHON YANG DIPAKAI ({len(used)}):",
        *[f"  - {p.name}" for _, p in sorted(used.items())],
        "",
        "FOLDER PENDUKUNG:",
        *[f"  - {d}\\ (tanpa {', '.join(sorted(SKIP_DIRS))})" for d in copied_dirs],
        "",
        "FILE PENDUKUNG:",
        *[f"  - {f}" for f in copied_files],
        "  - requirements.txt (dibuat otomatis dari import, versi dikunci)",
        "  - CARA_MENJALANKAN.txt",
        "",
        "PAKET PIP YANG DI-IMPORT:",
        *[f"  - {p}" for p in packages],
        "",
        f"FILE .py DI FOLDER ASLI YANG TIDAK DIPAKAI APLIKASI ({len(unused)}):",
        "(test, skrip perbaikan sekali jalan, cadangan. TIDAK disalin.)",
        *[f"  - {n}" for n in unused],
        "",
        "Catatan: modul yang dimuat dengan cara tidak biasa (mis. importlib",
        "atau exec) tidak terdeteksi. Jika aplikasi di folder baru error",
        "'ModuleNotFoundError', salin modul itu dari folder asli.",
    ]
    (TARGET / "LAPORAN_KUMPULAN.txt").write_text("\n".join(report), encoding="utf-8")

    print("\n".join(report))

    print("\nMembuat file ZIP...")
    zip_path = shutil.make_archive(str(TARGET), "zip", TARGET.parent, TARGET.name)
    size_mb = Path(zip_path).stat().st_size / 1_048_576
    print(f"\nSELESAI.")
    print(f"  Folder : {TARGET}")
    print(f"  ZIP    : {zip_path}  ({size_mb:.0f} MB)  <- kirim file ini ke temanmu")


if __name__ == "__main__":
    main()
