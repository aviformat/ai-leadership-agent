# AI Leadership Insight Agent

RAG-based agent that answers leadership questions over company documents. Ingest PDFs, reports, and notes; ask in natural language; get grounded answers with reasoning and sources. Supports multi-step retry when context is insufficient.

---

## Pipeline

End-to-end flow in two phases:

```
┌─────────────────────────────────────────────────────────────────────────────┐
│  INGEST (once)                                                               │
│  Documents → Load (Docling) → Chunk → Embed → Vector store (ChromaDB)      │
└─────────────────────────────────────────────────────────────────────────────┘
                                        │
                                        ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│  QUERY (on demand)                                                           │
│  Question → Retrieve (top-k chunks) → Generate (LLM) → Answer + sources      │
│  If answer is "Insufficient" → Rewrite question → Broader retrieve → Generate│
└─────────────────────────────────────────────────────────────────────────────┘
```

| Step | What happens |
|------|----------------|
| **Load** | PDF, DOCX, TXT, etc. → plain text (Docling for binary formats). |
| **Chunk** | Text split into overlapping segments (configurable size/overlap). |
| **Embed** | Chunks embedded with sentence-transformers; vectors stored in ChromaDB. |
| **Retrieve** | Query embedded; top-k similar chunks returned. |
| **Generate** | Chunks + question sent to LLM; response includes reasoning and answer. |
| **Retry** | If answer is insufficient, question is rewritten and retrieval is retried once with broader settings. |

---

## Quick Start

**1. Install**

```bash
git clone <repo-url>
cd ai-leadership-agent
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

**2. Configure**

```bash
cp .env.example .env
# Set OPENAI_API_KEY=sk-... in .env
```

Model and retrieval settings: `config/default.yaml` (e.g. `llm.model`, `retrieval.top_k`).

**3. Ingest then query**

```bash
Ingestion :
python main.py ingest sample_docs

Queries
python main.py query "What is our current revenue trend?"
python main.py query “What were the key risks highlighted in the last quarter?”
```

**4. (Optional) Run validation**

```bash
python run_validation.py
# Optional: python run_validation.py --plot
```

Outputs go to `validation/output/` (JSON report and optional plot).

---

## For Different Users

| If you want to… | Do this |
|----------------|--------|
| **Run and test** | Follow Quick Start above; use `sample_docs/` or your own document folder. |
| **Change model or API** | Edit `.env` (API key) and `config/default.yaml` (e.g. `llm.model`, `retrieval.embedding_model`). |
| **Understand the pipeline** | See [Pipeline](#pipeline) above and [docs/PROJECT_PLAN.md](docs/PROJECT_PLAN.md). |
| **Evaluate on fixed questions** | Use `run_validation.py` and inspect `validation/output/validation_report.txt`. |
| **Extend or contribute** | See [Project structure](#project-structure) and `docs/` (PROJECT_PLAN, SOLUTION, OVERVIEW). |

---

## Example Questions

- What is our current revenue trend?
- Which departments are underperforming?
- What were the key risks highlighted in the last quarter?
- What is our payment volume growth?
- Summarize our current operational status.

Answers are natural language: reasoning (which context supports the answer), then a concise answer, then source documents.

---

## Project Structure

| Path | Role |
|------|------|
| `main.py` | Entry: `ingest <path>`, `query "<question>"`. |
| `agents/` | LangGraph: retrieve → generate (and optional rewrite-and-retry). |
| `ingestion/` | Load docs (Docling), chunk, feed into embedding pipeline. |
| `retrieval/` | Embeddings (sentence-transformers), ChromaDB, retriever. |
| `llm/` | OpenAI client and prompts (RAG, query rewrite). |
| `config/` | `default.yaml`; override with `local.yaml` or CLI `--config`. |
| `validation/` | Validation queries and `run_validation.py` output. |
| `evaluation/` | Retrieval/citation metrics. |
| `docs/` | [PROJECT_PLAN.md](docs/PROJECT_PLAN.md), SOLUTION.md, OVERVIEW.md. |

---

## Requirements

- Python 3.10+
- OpenAI API key (for the LLM); store in `.env` as `OPENAI_API_KEY`.

First run may take a few minutes (embedding model and Docling assets download).

---

## Documentation

- **[docs/PROJECT_PLAN.md](docs/PROJECT_PLAN.md)** — Pipeline, libraries, alternatives, improvements, roadmap.
- **docs/SOLUTION.md** — Assignment interpretation, design choices, assumptions.
- **docs/OVERVIEW.md** — Task overview and how this repo implements it.
