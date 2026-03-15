# agents

## Purpose of the folder

Orchestration agents that run the RAG flow using **LangGraph**: they use retrieval and the LLM to answer leadership questions. The graph defines a clear workflow (retrieve → generate) and supports **multi-step RAG**: if the first answer is “Insufficient information,” the graph rewrites the question and retries with a broader retrieval (higher top_k, lower threshold) once.

## Files inside

| File | Description |
|------|-------------|
| `graph.py` | LangGraph definition: `LeadershipState` (question, retrieved_chunks, context, answer, sources; optional retry_count, current_retrieval_question, retrieval_overrides), `retrieve` node, `generate` node, `rewrite_and_retry` node, conditional edge after generate, `build_leadership_graph(config)` returning a compiled graph. |
| `leadership_agent.py` | `LeadershipInsightAgent(config)` wraps the compiled graph; `answer(question)` invokes the graph with `{"question": question}` and returns `{answer, sources}`. |
| `__init__.py` | Exposes `LeadershipInsightAgent`. |
| `README.md` | This file. |

## How it interacts with the rest of the system

- **Graph**: `retrieve` node uses `retrieval.Retriever` (with optional top_k/similarity_threshold overrides for retry) to get top-k chunks and build context; `generate` node uses `llm.get_llm_client` and `llm.prompts.load_prompt("rag_leadership", ...)` then `client.complete(messages)` to produce a concise, factual answer. If the answer indicates insufficient information and retry_count &lt; 1, `rewrite_and_retry` runs (LLM rewrites the question via `load_prompt("rewrite_query", ...)`), then the graph runs `retrieve` again with the rewritten query and broader params and `generate` again.
- **main.py**: The `query` command creates `LeadershipInsightAgent(config)` and calls `agent.answer(question)`; it does not call retrieval or LLM directly.
- **Task 1 alignment**: Ingest/process docs (ingestion/), retrieve relevant info (retrieval/), generate concise factual answer (this agent). Future autonomous research can add more nodes or tools.
