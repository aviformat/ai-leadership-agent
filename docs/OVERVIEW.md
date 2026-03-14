# Overview – AI Leadership Insight Agent

## Organization goal

Build an AI-powered assistant for leadership that can:

1. **Task 1 (current):** Answer questions about the company’s current status and performance using internal documents.
2. **Future:** Evolve into an autonomous research and decision-making system for open-ended strategic questions.

## Task 1 – AI Leadership Insight Agent

### Objective

Build an agent that understands company documents and answers leadership questions about the organization’s current working, performance, and status.

### Inputs

- A folder of company documents, e.g.:
  - Annual reports  
  - Quarterly reports  
  - Strategy notes  
  - Operational updates  
- A natural-language question from leadership  

### Example questions

- “What is our current revenue trend?”
- “Which departments are underperforming?”
- “What were the key risks highlighted in the last quarter?”

### Functional requirements

1. **Ingest and process** company documents.  
2. **Retrieve** relevant information for a given question.  
3. **Generate** a concise, factual answer **grounded in the documents**.

### Constraints

- Use **Python**.
- Any LLM / embedding approach may be used.

## How this repo implements Task 1

| Requirement | Implementation |
|-------------|----------------|
| Ingest and process documents | `ingestion/`: document loader (PDF, DOCX, TXT, MD), chunker, pipeline that embeds and stores chunks in ChromaDB. |
| Retrieve relevant information | `retrieval/`: sentence-transformers embeddings, ChromaDB vector store, retriever returning top-k chunks. |
| Generate concise, factual answer | `agents/`: **LangGraph** with `retrieve` → `generate` nodes; LLM (OpenAI) with a prompt that enforces “only from context” and “Insufficient information in the documents” when needed. |

The agent is orchestrated by a **LangGraph** (see `agents/graph.py`): state carries question, retrieved chunks, context, answer, and sources; the graph runs retrieve then generate and returns the answer and sources.
