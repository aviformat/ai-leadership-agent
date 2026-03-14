# AI Leadership Insight Agent

A **working Python codebase** for an AI agent that answers leadership questions about company performance and status using internal documents (RAG). Suitable for submission as a GitHub repo: run, test, and validate with the steps below.

---

## What This Repo Does

- **Ingests** company documents (PDF, DOCX, TXT, etc.) and builds a searchable index.
- **Answers** natural-language questions with **natural-language outputs** (reasoning + answer + report-style detail, grounded in the documents).
- **Sample inputs** from the assignment (e.g. revenue trend, underperforming departments, key risks) → **NL outputs** with appropriate detail and sections.

---

## Requirements

- **Python 3.10+**
- **API key**: OpenAI (for the LLM). You can use your own key for testing; see Configuration.

---

## 1. Clone and Install

```bash
git clone <this-repo-url>
cd ai-leadership-agent
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

*(First run may take a few minutes to download the embedding model and Docling assets.)*

---

## 2. Configuration (API Key & Model)

- **API key:** Copy `.env.example` to `.env` and set your OpenAI API key. The app loads `.env` automatically.

  ```bash
  cp .env.example .env
  # Edit .env and set: OPENAI_API_KEY=sk-your-key
  ```

- **Model name:** The LLM and embedding models are set in **`config/default.yaml`** (no key stored there, only names):

  - **LLM:** `llm.model` — default **`gpt-4o-mini`** (OpenAI).
  - **Embeddings:** `retrieval.embedding_model` — default **`sentence-transformers/all-MiniLM-L6-v2`**.

  You can override these in `config/local.yaml` or via a custom config file.

---

## 3. Run It

### Ingest documents

Use the provided sample documents (PDFs in `sample_docs/`):

```bash
python main.py ingest sample_docs
```

Or use your own folder:

```bash
python main.py ingest /path/to/your/company_docs
```

### Ask questions (NL in → NL out)

```bash
python main.py query "What is our current revenue trend?"
python main.py query "Which departments are underperforming?"
python main.py query "What were the key risks highlighted in the last quarter?"
```

Outputs are **natural-language**: reasoning (why the answer is supported by the docs), then a concise answer, then source documents. Format is suitable for report-style use.

---

## 4. Test with the Validation Set

A validation set of sample questions (from the assignment) and an evaluation script are provided:

```bash
python run_validation.py
```

This runs the agent on the validation queries, prints answers and sources, and optionally writes a short report and metrics (e.g. retrieval scores). See **`validation/README.md`** and **`docs/SOLUTION.md`** for assumptions and evaluation details.

---

## 5. Sample Input Questions (from Assignment)

These NL inputs are supported; the agent returns NL outputs with appropriate detail and report sections:

| Question |
|----------|
| What is our current revenue trend? |
| Which departments are underperforming? |
| What were the key risks highlighted in the last quarter? |

Additional examples: *“What is our payment volume growth?”*, *“Summarize operational status.”*

---

## 6. Project Layout

| Folder | Purpose |
|--------|---------|
| `agents/` | LangGraph agent (retrieve → generate). |
| `ingestion/` | Docling-based document loading, chunking, indexing. |
| `retrieval/` | Embeddings (sentence-transformers), ChromaDB, retriever. |
| `llm/` | LLM client (OpenAI) and RAG prompts. |
| `config/` | `default.yaml` (model names, thresholds); override with `local.yaml` or `.env`. |
| `validation/` | Validation queries and expected source hints; used by `run_validation.py`. |
| `evaluation/` | Metrics for retrieval and citations. |
| `docs/` | SOLUTION.md (understanding, assumptions), OVERVIEW. |

---

## 7. Optional: Graphs / Plots

- **`run_validation.py`** can write retrieval metrics (e.g. scores per query) to a JSON or table. You can plot these with pandas/matplotlib from the generated data.
- For custom plots (e.g. by dataset or query type), use the validation output or add a small script in `validation/` that reads `run_validation.py` output and generates figures.

---

## 8. Documentation and Assumptions

- **`docs/SOLUTION.md`** — Solution dump: understanding of the assignment, design choices, and assumptions.
- **`docs/OVERVIEW.md`** — Task 1 overview and how this repo implements it.

---

## Summary

- **Working repo:** Run `ingest` then `query` (or `run_validation.py`) to test.
- **Config:** API key in `.env`; **model name** and other settings in **`config/default.yaml`**.
- **NL in → NL out:** Sample questions from the paper supported; outputs include reasoning, answer, and report-style detail.
- **Validation:** Use `validation/` and `run_validation.py` to test on the provided queries and optionally produce metrics/plots.
