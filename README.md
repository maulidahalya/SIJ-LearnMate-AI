# SIJ LearnMate AI

SIJ LearnMate AI is a local, Streamlit-based learning assistant that combines textbook retrieval, optional local AI explanations, visual references, and adaptive quizzes.

## Main features

- Textbook-oriented information retrieval using BM25.
- Optional Qwen3 responses through a local Ollama service.
- Interactive learning conversations.
- Visual references to textbook pages.
- A structured question bank and adaptive quiz flow.
- Learning progress and local safety/event logging.

## Requirements

- Python 3.13 is the development environment recorded for the supplied project.
- Install Python packages:

```bash
python -m pip install -r requirements.txt
```

- For optional local AI responses, install Ollama, start its local service, and download the model:

```bash
ollama pull qwen3:1.7b
```

The application expects Ollama at `http://localhost:11434`.

## Run locally

From the project root:

```bash
python -m streamlit run app.py
```

Streamlit will print the local URL in the terminal.

## Local learning corpus

The original textbook PDFs and the extracted `data/knowledge_base.json` are intentionally not committed in this repository. The PDFs may be subject to publisher licensing terms, and the extracted knowledge base contains text derived from those books.

To enable textbook retrieval and page-level source verification:

1. Place the PDF files that you are authorized to use in `sources/`.
2. Generate the local knowledge base:

```bash
python extract_knowledge.py
```

3. Keep `data/knowledge_base.json` on your local machine. It is excluded by `.gitignore`.

The question bank at `data/bank_soal.json` is included. Local databases, logs, evaluation outputs, backups, generated page images, and virtual environments are excluded from version control.

## Notes

- This repository is a source-code snapshot; it does not include the original local Python virtual environment.
- Do not commit API keys, passwords, personal learning-history databases, or copyrighted learning materials unless you have the necessary rights and have intentionally chosen an appropriate private storage location.
