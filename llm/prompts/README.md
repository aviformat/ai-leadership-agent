# llm/prompts

## Purpose of the folder

Stores prompt templates as plain text files so that prompt wording and structure can be changed without touching application code. The rest of the system loads prompts by name and fills in placeholders (e.g. `{context}`, `{question}`).

## Files inside

| File | Description |
|------|-------------|
| `templates.py` | `load_prompt(name, **kwargs)` finds `{name}.txt` in this folder, reads it, and formats it with the given kwargs. Falls back to `rag_leadership.txt` if the requested name is missing. |
| `rag_leadership.txt` | RAG prompt for leadership Q&A: system instructions, context block, question, and instruction to cite sources and respond with “Insufficient information in the documents.” when appropriate. |
| `rewrite_query.txt` | Used by the multi-step RAG retry: given an original question that had insufficient context, asks the LLM to output a single broader or rephrased question. |
| `README.md` | This file. |

## How it interacts with the rest of the system

- **Agents**: The leadership agent (in **agents/**) calls `load_prompt("rag_leadership", context=..., question=...)` to build the user message. Only the agent uses prompts; ingestion and retrieval do not.
- **llm/client.py** is independent of this folder; it only receives already-built messages. To add a new prompt, add a new `.txt` file and call `load_prompt("new_name", ...)` from the agent or another caller.
