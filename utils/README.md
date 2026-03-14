# utils

## Purpose of the folder

Shared infrastructure used across the app: loading and merging configuration (YAML + env) and setting up logging. This keeps config and logging in one place so the rest of the system stays stateless and testable.

## Files inside

| File | Description |
|------|-------------|
| `config.py` | `load_config(config_path?)` loads `config/default.yaml`, merges `config/local.yaml` if present, then any override file path. Injects `OPENAI_API_KEY` into `config["llm"]`. Returns a single merged dict. |
| `logging_config.py` | `setup_logging(config)` configures the root logger from a config dict (e.g. `logging.level`, `logging.format`); supports plain or JSON-style output. |
| `__init__.py` | Re-exports `load_config`, `setup_logging`. |
| `README.md` | This file. |

## How it interacts with the rest of the system

- **main.py**: Calls `load_config()` (and optionally `load_config(args.config)`) and `setup_logging(config.get("logging", {}))` at startup before creating pipelines or agents. The same config object is then passed into ingestion, retrieval, llm, and agents.
- **Other modules** (ingestion, retrieval, llm, agents) do not import `utils.config` or `utils.logging_config`; they receive the config dict and assume logging is already configured. That keeps them easy to test with a custom config and avoids circular imports.
