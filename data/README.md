# Local data

`bank_soal.json` is the question bank tracked with the source code.

`knowledge_base.json` is generated locally from the textbook PDFs placed in `../sources/` by running:

```bash
python extract_knowledge.py
```

The generated knowledge base is excluded from Git because it contains text extracted from the source books. Keep the generated file on the local machine and ensure you have the necessary rights to use the source materials.
