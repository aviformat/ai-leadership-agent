# config

## Purpose of the folder

Holds all configuration for the AI Leadership Insight Agent. Settings are loaded at startup and passed into ingestion, retrieval, LLM, and logging so the system stays config-driven instead of hardcoded.

## Files inside

| File | Description |
|------|-------------|
| `default.yaml` | Base configuration: ingestion (extensions, chunk size/overlap), retrieval (embedding model, top_k, threshold), vector_store (type, path, collection), **llm (provider, model name, temperature, max_tokens)** — the model you use is set here (e.g. `gpt-4o-mini`); API key is in `.env`. |
| `local.yaml` | Optional overrides (e.g. local paths, API keys). Git-ignored; not committed. |
| `README.md` | This file. |

## How it interacts with the rest of the system

- **main.py** calls `utils.config.load_config()` (optionally with `--config` path); that function reads `default.yaml`, then merges `local.yaml` if present, then any file passed via CLI. It also injects `OPENAI_API_KEY` from the environment into `config["llm"]`.
- The merged config dict is passed into **ingestion** (pipeline), **retrieval** (embeddings, vector store, retriever), **llm** (client), and **utils** (logging). No component reads config files directly; they all receive the same config object for testability and a single source of truth.
