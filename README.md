# Task 03: cleaning NCERT Biology passages

Fixes three problems in the RAGUnderPressure baseline: (1) repeated footer
`Reprint 2026-27`, (2) running headers and page numbers, (3) hard line wraps,
hyphenated line ends and double spaces. Only the `text` field changes.

Tested with Python 3.13.7 and pymupdf 1.28.2. The scripts use only the standard library.

## Reproduce
Run from the RAGUnderPressure folder, with the PDFs in NCERT_RAG_DATA:

    python scripts/extract_pages.py --output generated/task03-baseline.jsonl
    python scripts/validate_retrieval.py --passages generated/task03-baseline.jsonl
    python <path-to>/rag-task-03/clean_passages.py --input generated/task03-baseline.jsonl --output generated/task03-improved.jsonl
    python scripts/validate_retrieval.py --passages generated/task03-improved.jsonl
    python <path-to>/rag-task-03/check_changes.py --baseline generated/task03-baseline.jsonl --improved generated/task03-improved.jsonl --show <passage_id> ...

Results: 480 passages before and after, 480 footers removed, 442 headers removed, 478 passages re-flowed.