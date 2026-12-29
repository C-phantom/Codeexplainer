# Explainer.AI — Code Explainer Agent

A small Streamlit-based tool to analyze code, produce a high-level summary, a detailed line-by-line explanation, and identify potential bugs or code smells using a modular node graph.

## Features

- Detect implementation language and generate an analysis.
- Produce a summary and a line-by-line explanation of provided code.
- Detect potential bugs and technical debt.
- Retrieve contextual project sources to enrich analysis.
- Export a combined report for offline review.

## Quickstart

### Prerequisites

- Python 3.10+ (recommended)
- A virtual environment (venv, conda, etc.)

### Setup (Windows PowerShell)

```powershell
# Activate existing venv (if present)
& ".venv-1\Scripts\Activate.ps1"

# Install dependencies
pip install -r requirements.txt
```

### Run the app

```powershell
Copy-Item .env.example .env
streamlit run app.py
```

Open the URL shown by Streamlit (usually http://localhost:8501).

### Gemini API configuration

The app uses the Gemini Developer API. Add your Gemini API key to `GEMINI_API_KEY` in your local `.env` file. The `.env` file is excluded from Git; never put the key directly in source code or commit it.

If a credential has already been shared or committed, revoke or rotate it with its provider. Removing it from the current files does not remove it from Git history.

## Project layout

- [app.py](app.py) — Streamlit UI and presentation layer.
- [node.py](node.py) — Core node implementations (retrieval, analysis, explanation, bug detection, formatter).
- [graph.py](graph.py) — Node graph orchestration.
- [prompts.py](prompts.py) — Prompt templates used by LLM nodes.
- [state.py](state.py) — Application state helpers.
- [rag/](rag) — RAG helpers: ingestion, embedding, retrieval, vector DB.
- [vector_db/](vector_db) — Generated local vector database; excluded from Git.
- Tests: `test_rag.py`, `test_retrieval_integration.py` — integration/unit tests.

## Notes & Recent Fixes

- The "Line-by-Line Breakdown" UI tab now displays the actual line-by-line `explanation` produced by the node graph (see [app.py](app.py)). This replaced a previous bug that showed the `summary` there instead.

## Running tests

```powershell
pytest -q
```

## Contributing

Feel free to open issues or submit PRs. When changing prompt templates, try to include example inputs and expected outputs to help maintain behavior.

---

If you want, I can also generate a `requirements.txt` or run the app/tests to verify everything works.