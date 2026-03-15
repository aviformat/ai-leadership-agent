# Complete Project Plan – AI Leadership Insight Agent

This document describes the full pipeline, library choices with alternatives, improvement options per component, and future roadmap. It lives in the repo at `docs/PROJECT_PLAN.md` and is linked from the root [README](../README.md).

---

## 1. End-to-end pipeline

The system has two main flows: **ingestion** (one-time or periodic) and **query** (on demand). Validation reuses the query flow over a fixed set of questions.

```mermaid
flowchart LR
  subgraph ingest [Ingestion Pipeline]
    A[main.py ingest] --> B[document_loader]
    B --> C[chunker]
    C --> D[embeddings]
    D --> E[vector_store]
  end
  subgraph query [Query Pipeline]
    F[main.py query] --> G[LeadershipInsightAgent]
    G --> H[LangGraph invoke]
    H --> I[retrieve node]
    I --> J[generate node]
    J --> K{insufficient?}
    K -->|yes, retry left| L[rewrite_and_retry]
    L --> I
    K -->|no| M[answer plus sources]
  end
  E -.->|"persisted index"| I
```

**Ingestion (offline)**

1. **Entry:** `main.py` `run_ingest(config_path, docs_path)` loads config via `utils/config.py` (default.yaml + local + .env for `OPENAI_API_KEY`).
2. **Load:** `ingestion/document_loader.py` – `load_documents()` walks the docs path; for each file, `.txt`/`.md` are read as plain text; PDF/DOCX/PPTX/XLSX/HTML use **Docling** (`DocumentConverter().convert()` → `export_to_markdown()`). Output: `Document` objects (id, source_path, text, file_type, metadata).
3. **Chunk:** `ingestion/chunker.py` – `chunk_text()` splits each doc’s text into overlapping segments (configurable `chunk_size`/`chunk_overlap`), with break points at sentence/paragraph boundaries. Output: list of `Chunk` (text, source_id, chunk_index, start_char, end_char).
4. **Embed:** `retrieval/embeddings.py` – `get_embedding_model()` returns a **sentence-transformers** model; pipeline calls `embed_model.embed(texts)` in batches (e.g. 64) to produce vectors.
5. **Store:** `retrieval/vector_store.py` – `get_vector_store()` returns **ChromaDB**; pipeline calls `add(texts, embeddings, metadatas, ids)`. Metadata includes source_id, chunk_index, indexed_at; persist path from config.

**Query (online)**

1. **Entry:** `main.py` `run_query(config_path, question)` loads config, builds `agents/leadership_agent.py` `LeadershipInsightAgent`, calls `agent.answer(question)`.
2. **Graph:** `agents/graph.py` – `build_leadership_graph()` compiles a LangGraph: **START → retrieve → generate → conditional**. State: `LeadershipState` (question, retrieved_chunks, context, answer, sources; optional retry_count, current_retrieval_question, retrieval_overrides).
3. **Retrieve node:** Uses `retrieval/retriever.py` – `Retriever(config)`; `retrieve(query, top_k=..., similarity_threshold=...)` embeds the query (or rewritten query on retry), calls `vector_store.query()` with optional overrides, builds `context` and `sources`.
4. **Generate node:** If context is empty, returns “Insufficient information in the documents.” Otherwise loads `llm/prompts/rag_leadership.txt`, fills `{context}` and `{question}`, calls `llm/client.py` `OpenAIClient.complete(messages)` (with tenacity retries), returns the model reply as the answer.
5. **Multi-step RAG (implemented):** After generate, a conditional edge checks if the answer indicates insufficient information and `retry_count < 1`. If so, the **rewrite_and_retry** node runs: the LLM rewrites the question (broader or rephrased) using `llm/prompts/rewrite_query.txt`, and state is updated with `current_retrieval_question`, `retrieval_overrides` (e.g. top_k=20, similarity_threshold=0.1) for a broader second retrieval. The graph then runs **retrieve** again (with the rewritten query and overrides) and **generate** again. Only one retry is allowed to avoid loops.
6. **Output:** Graph state’s `answer` and `sources` are returned to main and printed.

**Validation:** `run_validation.py` loads `validation/validation_queries.yaml`, builds the same graph, invokes it per query, collects answers/sources and retrieval stats via `evaluation/metrics.py`, writes `validation_results.json` and `validation_report.txt`; optional `--plot` uses matplotlib to plot retrieval metrics.

---

## 2. Library choices and alternatives

| Component | Library | Reason | Alternatives |
|-----------|----------|--------|---------------|
| **Document extraction** | **Docling** | Single stack for PDF, DOCX, PPTX, XLSX, HTML; good layout/tables; active project. | PyMuPDF (PDF only, fast); Unstructured (many formats, heavier); pdfplumber + python-docx (split stack). |
| **Chunking** | **Custom** (regex sentence/paragraph breaks) | No extra dependency; full control over overlap and boundaries; simple. | LangChain TextSplitter; tiktoken-based chunking; semantic chunkers (e.g. embedding similarity). |
| **Embeddings** | **sentence-transformers** (e.g. all-MiniLM-L6-v2) | Local, no API key; good for short passages; project uses HF cache under `.cache`. | OpenAI embeddings (API, cost); Cohere; Voyage; open-source (e.g. BGE, E5) via sentence-transformers. |
| **Vector store** | **ChromaDB** | File-based, no server; simple add/query; sufficient for thousands of chunks. | Pinecone, Weaviate, Qdrant (hosted/scalable); FAISS (in-memory); LanceDB. |
| **Orchestration** | **LangGraph** | Explicit retrieve→generate DAG; state is first-class; easy to extend (e.g. multi-step RAG, tools). | LangChain LCEL; custom Python; CrewAI. |
| **LLM** | **OpenAI** (e.g. gpt-4o-mini) | Reliable API, good instruction-following; model name in config. | Anthropic, Gemini, local (Ollama, vLLM), Azure OpenAI. |
| **Config** | **PyYAML** + **python-dotenv** | YAML for nested config; .env for secrets; merge order: default → local → CLI. | TOML; Pydantic Settings; env-only. |
| **Retries** | **tenacity** | Declarative retries on LLM client. | Manual try/except; backoff library. |
| **Validation plots** | **matplotlib** + **numpy** | Simple bar charts for retrieval metrics. | Plotly; seaborn; no plots (JSON only). |

---

## 3. Improvement alternatives by component

- **Document loader:** Add optional caching of extracted text by file path + mtime to skip re-extraction; add size/type limits; support more Docling options (e.g. table extraction modes).
- **Chunker:** Remove any debug print in `ingestion/chunker.py`; add semantic chunking or hybrid (sentence + semantic); make break patterns configurable.
- **Embeddings:** Support multiple backends (e.g. OpenAI) behind the same `EmbeddingModel` interface; add optional embedding cache for repeated queries; consider larger models (e.g. BGE) for better quality.
- **Vector store:** Add optional filters (e.g. by source_id or date) in query; support other backends via same `VectorStore` interface; tune index (e.g. HNSW parameters in Chroma).
- **Retriever:** Add reranker (e.g. cross-encoder or Cohere rerank) after vector search; add hybrid (keyword + vector) or multi-query expansion; make top_k/threshold query-dependent.
- **LLM / prompt:** Add structured output (e.g. JSON for Reasoning + Answer) for parsing; support multiple prompt templates; add optional citation formatting (e.g. [1], [2] with source list).
- **Agent / graph:** Add optional human-in-the-loop or tool nodes; add logging of intermediate state for debugging; make retry limits and broader-search params configurable.
- **Evaluation:** Use `expected_sources` in validation YAML and report citation score via `evaluation/metrics.py` `format_citation_score`; add answer-quality checks (e.g. LLM-as-judge or key-fact overlap).

---

## 4. Future improvements

- **Multi-step RAG:** Implemented: on “Insufficient” answer, question is rewritten and a second retrieval (broader top_k and lower threshold) is run, then generate again (one retry).
- **Tools:** Give the agent tools (e.g. “search_docs,” “list_sources”) and let the graph decide when to call them.
- **Multi-document / temporal reasoning:** Explicit doc-level or time-window filters and prompts that ask for trends or comparisons across periods.
- **Stricter evaluation:** Ground-truth answers or key facts per query; automated scoring (faithfulness, relevance) and dashboards.
- **Scale and ops:** Async ingestion; batch embedding jobs; optional remote vector DB; health checks and monitoring.
- **Security and governance:** Document-level access control; audit log of queries and sources; PII handling in chunks.
- **Notebook / API:** Jupyter notebook for demo; optional REST API (e.g. FastAPI) for ingest and query endpoints.
