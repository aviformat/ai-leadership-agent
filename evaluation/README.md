# evaluation

## Purpose of the folder

Provides metrics and helpers to evaluate retrieval and RAG behavior (e.g. retrieval score stats, citation overlap with ground truth). It is optional for the main ingest/query flow but supports quality checks and future benchmarks.

## Files inside

| File | Description |
|------|-------------|
| `metrics.py` | `compute_retrieval_metrics(chunks, score_attr)` returns a `RetrievalMetrics` dataclass (num_retrieved, avg/min/max score). `format_citation_score(sources, expected_sources?)` returns the fraction of returned sources that appear in the expected set (or 1.0/0.0 when no expected set is given). |
| `__init__.py` | Re-exports `compute_retrieval_metrics`, `format_citation_score`. |
| `README.md` | This file. |

## How it interacts with the rest of the system

- **Retrieval / agents**: Not used by the core pipeline. Scripts or the agent can call `compute_retrieval_metrics(retriever.retrieve(query))` to log retrieval quality, or `format_citation_score(response["sources"], expected)` when ground-truth sources exist (e.g. eval set).
- **docs**: Evaluation criteria and benchmark designs can live in **docs/**; this folder holds the code that computes the metrics. The main ingest and query commands do not depend on evaluation.
