# agents

## Purpose of the folder

Orchestration agents that run the RAG flow using **LangGraph**: they use retrieval and the LLM to answer leadership questions. The graph defines a clear workflow (retrieve → generate) and can evolve later (e.g. multi-step research, decision-making).

## Files inside

| File | Description |
|------|-------------|
| `graph.py` | LangGraph definition: `LeadershipState` (question, retrieved_chunks, context, answer, sources), `retrieve` node, `generate` node, `build_leadership_graph(config)` returning a compiled graph. |
| `leadership_agent.py` | `LeadershipInsightAgent(config)` wraps the compiled graph; `answer(question)` invokes the graph with `{"question": question}` and returns `{answer, sources}`. |
| `__init__.py` | Exposes `LeadershipInsightAgent`. |
| `README.md` | This file. |

## How it interacts with the rest of the system

- **Graph**: `retrieve` node uses `retrieval.Retriever` to get top-k chunks and build context; `generate` node uses `llm.get_llm_client` and `llm.prompts.load_prompt("rag_leadership", ...)` then `client.complete(messages)` to produce a concise, factual answer.
- **main.py**: The `query` command creates `LeadershipInsightAgent(config)` and calls `agent.answer(question)`; it does not call retrieval or LLM directly.
- **Task 1 alignment**: Ingest/process docs (ingestion/), retrieve relevant info (retrieval/), generate concise factual answer (this agent). Future autonomous research can add nodes or subgraphs.
