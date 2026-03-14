# Validation

This folder holds the **validation set** and outputs for testing the AI Leadership Insight Agent.

## Purpose

- **validation_queries.yaml** – Sample natural-language questions (including the three from the assignment) and optional expected-source hints. Used by `run_validation.py` to run the agent and collect answers, sources, and retrieval metrics.
- **output/** – Created when you run `run_validation.py`; contains:
  - `validation_results.json` – Per-query answers, sources, and retrieval stats (for scripting or plotting).
  - `validation_report.txt` – Human-readable report of the same.
  - `validation_plot.png` – Optional bar charts (chunks per query, avg score per query) when run with `--plot`.

## How to run

1. Ingest documents first:  
   `python main.py ingest sample_docs`
2. From the project root:  
   `python run_validation.py`
3. Optional: generate plots:  
   `python run_validation.py --plot`
4. Optional: custom output directory:  
   `python run_validation.py --out-dir /path/to/output`

## Files

| File | Description |
|------|-------------|
| `validation_queries.yaml` | List of queries (id, question, optional expected_sources). |
| `README.md` | This file. |
| `output/validation_results.json` | Written by `run_validation.py`; input for custom plots. |
| `output/validation_report.txt` | Written by `run_validation.py`; summary report. |
| `output/validation_plot.png` | Written by `run_validation.py --plot`; retrieval metrics charts. |

## Interaction with the rest of the system

- **run_validation.py** (project root) loads config, builds the LangGraph agent, and runs each validation query; it uses **evaluation/metrics.py** for retrieval metrics and writes under **validation/output/**.
- The agent uses the same ingestion and retrieval stack as `main.py query`; ensure the vector store is populated before running validation.
