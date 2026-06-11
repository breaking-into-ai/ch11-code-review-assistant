# AI Code Review Assistant

> Analyzes GitHub PRs against your coding standards using RAG + structured LLM output.

Companion project for **Breaking Into AI**, Chapter 11: *Your First End-to-End AI Project*. This is the book's recommended portfolio centerpiece — PR ingestion, RAG over a coding-standards knowledge base, structured analysis with Pydantic validation, model routing, and a precision/recall evaluation suite.

## How It Works
- Fetches PR diffs via the GitHub API and parses them into reviewable hunks
- Retrieves relevant coding standards per hunk (ChromaDB + text-embedding-3-small)
- Analyzes each hunk with GPT-4o-mini, routing large/security-sensitive hunks to GPT-4o
- Returns structured JSON: file, line, severity, category, issue, suggestion

## Quick Start
```bash
pip install -r requirements.txt
cp .env.example .env                 # add OPENAI_API_KEY and GITHUB_TOKEN
python scripts/index_standards.py    # one-time knowledge base build
uvicorn src.api.main:app --reload
```

## Evaluation
```bash
python -m src.evaluation.run_eval    # precision / recall / F1 on the labeled dataset
```
Build your own dataset: 20-30 labeled diffs in `src/evaluation/dataset/`. Track a prompt-evolution table in this README as you iterate — that table is your interview story.
