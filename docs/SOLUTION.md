# Solution Dump – AI Leadership Insight Agent

This document captures our understanding of the assignment, design choices, and assumptions. The problem is open-ended; we state our interpretation and how we built the system.

---

## 1. Understanding of the Assignment

- **Goal:** An AI agent that answers **leadership questions** about the company’s **current status and performance** using **internal documents** (e.g. annual/quarterly reports, strategy notes, operational updates).
- **Inputs:** A folder of company documents + **natural-language (NL) questions**.
- **Outputs:** **Natural-language answers** with appropriate detail and report-style structure (e.g. reasoning, answer, sources). The assignment explicitly asks for “NL inputs → NL outputs with appropriate details/report sections.”
- **Requirements:** Ingest documents, retrieve relevant content, generate concise factual answers grounded in the documents. Use Python; LLM/embedding approach is open.

We interpret “concise” as “no fluff,” not “one sentence”—answers can include short reasoning and structured sections (e.g. “Reasoning: …”, “Answer: …”, “Sources: …”) suitable for a leadership report.

---

## 2. Assumptions

- **Document set:** Single “company” corpus (one organization). No multi-tenant or document-level access control in this version.
- **Question scope:** Questions are about **current** status/performance/risks (e.g. revenue trend, underperforming departments, key risks). We do not assume temporal reasoning (e.g. “compare 2023 vs 2024”) beyond what is in the text.
- **Grounding:** Answers must be grounded in retrieved chunks. If nothing relevant is found, the agent responds with “Insufficient information in the documents.”
- **Evaluation:** We provide a **validation set** of sample questions (from the assignment) and optional expected-source hints. Evaluation is based on: (1) running the agent on these queries, (2) retrieval metrics (e.g. number and scores of retrieved chunks), (3) optional manual check of answer quality and citation.
- **API key:** Users supply their own OpenAI API key (e.g. via `.env`) for testing. No key is stored in the repo; the **model name** is in `config/default.yaml`.
- **Sample data:** The repo includes sample documents (e.g. Stripe-style or generic company PDFs) and the **same example questions** from the assignment for reproducibility.

---

## 3. Design Choices

| Area | Choice | Rationale |
|------|--------|-----------|
| **Orchestration** | LangGraph | Clear retrieve → generate flow; state (question, chunks, answer, sources) is explicit; easy to extend (e.g. multi-step or tools). |
| **Document extraction** | Docling | Single library for PDF, DOCX, PPTX, XLSX, HTML; good layout/table handling; avoids maintaining multiple extractors. |
| **Chunking** | Overlapping sentences, configurable size/overlap | Balances context length and retrieval granularity; sentence boundaries reduce mid-sentence cuts. |
| **Embeddings** | sentence-transformers (e.g. all-MiniLM-L6-v2) | Local, no extra API; good for semantic search on short passages. |
| **Vector store** | ChromaDB | Simple, file-based, no separate server; sufficient for thousands of chunks. |
| **LLM** | OpenAI (e.g. gpt-4o-mini) | Reliable, good instruction-following; model name in config so it can be swapped. |
| **RAG prompt** | “Reasoning” then “Answer” | Aligns with “report-style” and “appropriate detail”; reasoning cites which parts of the context support the answer. |
| **Retrieval threshold** | Configurable (default 0.2) | L2 distance is converted to a score; a low threshold avoids over-filtering when similarity scores are modest. |

---

## 4. What We Deliver

- **Working codebase:** Ingest → index → query; runnable via `main.py ingest` / `main.py query` and `run_validation.py`.
- **README:** How to run, test, and where to set API key and model name.
- **Config:** API key in `.env`; model name and all tunables in `config/default.yaml` (and optional `config/local.yaml`).
- **Sample questions (NL) → NL outputs:** The three assignment examples (revenue trend, underperforming departments, key risks) are supported; outputs include reasoning, answer, and sources.
- **Solution dump:** This document (understanding, assumptions, design).
- **Validation set:** Queries + optional expected-source hints; script to run validation and optionally produce metrics/plots (e.g. retrieval scores per query).

---

## 5. Optional Extensions (Not Required for Submission)

- **Graphs/plots:** Use validation run output (e.g. retrieval scores, chunk counts per query) to plot bar charts or similar.
- **Stricter evaluation:** Add expected “key facts” per query and compare model output (e.g. with an LLM-as-judge or keyword overlap).
- **Multi-step or tools:** LangGraph makes it easy to add a “search again” or “summarize by doc” step if needed.

---

## 6. How to Run and Validate

1. **Setup:** `pip install -r requirements.txt`, copy `.env.example` to `.env`, set `OPENAI_API_KEY`.
2. **Model:** See `config/default.yaml` → `llm.model` (e.g. `gpt-4o-mini`).
3. **Ingest:** `python main.py ingest sample_docs`
4. **Query:** `python main.py query "What is our current revenue trend?"`
5. **Validation:** `python run_validation.py` (uses `validation/validation_queries.yaml` and optionally writes metrics/report).

This satisfies the submission ask: working repo, README to run and test, config for API key and model name, NL in → NL out with report-style detail, solution dump, and a validation set to test the system.
