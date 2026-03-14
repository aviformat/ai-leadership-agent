# llm

## Purpose of the folder

Provides the interface to the language model used for RAG: a single client abstraction (with retry) and prompt templates stored as files, so generation logic stays separate from prompt copy and the LLM provider can be swapped.

## Files inside

| File | Description |
|------|-------------|
| `client.py` | `LLMClient` interface (`complete(messages, **kwargs)`). `OpenAIClient` implementation with tenacity retries. `get_llm_client(config)` factory. |
| `prompts/templates.py` | `load_prompt(name, **kwargs)` loads a `.txt` template from `llm/prompts/` by name and formats it with kwargs. |
| `prompts/rag_leadership.txt` | Default RAG prompt with placeholders `{context}` and `{question}`; instructs the model to answer only from context and to say “Insufficient information in the documents.” when needed. |
| `prompts/README.md` | Describes the prompts subfolder. |
| `__init__.py` | Re-exports `LLMClient`, `get_llm_client`, `load_prompt`. |
| `README.md` | This file. |

## How it interacts with the rest of the system

- **Agents**: The leadership agent calls `get_llm_client(config)` and `load_prompt("rag_leadership", context=..., question=...)`, then `client.complete(messages)`. No other module calls the LLM.
- **Config**: Uses `config.llm` (provider, model, temperature, max_tokens, api_key). `OPENAI_API_KEY` is injected by **utils.config** when loading config.
- **main.py** does not call the LLM directly; it goes through the agent. To add another provider, implement `LLMClient` and extend `get_llm_client` in `client.py`.
