"""
Run the AI Leadership Insight Agent on the validation set.

- Loads validation/validation_queries.yaml
- Invokes the agent (LangGraph) for each question
- Prints and saves answers, sources, and retrieval metrics
- Optionally writes a short report and JSON for plotting

Usage:
  python run_validation.py [--config CONFIG] [--out-dir DIR] [--plot]
  Ensure docs are ingested first: python main.py ingest sample_docs
"""

import argparse
import json
import logging
from pathlib import Path

import yaml

from agents.graph import build_leadership_graph
from evaluation.metrics import compute_retrieval_metrics
from utils.config import load_config
from utils.logging_config import setup_logging


def load_validation_queries(path: Path) -> list[dict]:
    """Load validation queries from YAML."""
    with open(path) as f:
        data = yaml.safe_load(f) or {}
    return data.get("queries", [])


def run_validation(
    config_path: str | None = None,
    out_dir: Path | None = None,
    do_plot: bool = False,
) -> None:
    base = Path(__file__).resolve().parent
    config = load_config(config_path)
    setup_logging(config.get("logging", {}))
    out_dir = out_dir or base / "validation" / "output"
    out_dir.mkdir(parents=True, exist_ok=True)

    queries_path = base / "validation" / "validation_queries.yaml"
    if not queries_path.exists():
        raise FileNotFoundError(f"Validation queries not found: {queries_path}")
    queries = load_validation_queries(queries_path)

    graph = build_leadership_graph(config)
    results = []

    for item in queries:
        qid = item.get("id", "unknown")
        question = item.get("question", "")
        if not question:
            continue
        state = graph.invoke({"question": question})
        answer = state.get("answer", "")
        sources = state.get("sources", [])
        chunks = state.get("retrieved_chunks", [])
        metrics = compute_retrieval_metrics(chunks, score_attr="score")

        results.append({
            "id": qid,
            "question": question,
            "answer": answer,
            "sources": sources,
            "num_retrieved": metrics.num_retrieved,
            "avg_score": round(metrics.avg_score, 4),
            "min_score": round(metrics.min_score, 4),
            "max_score": round(metrics.max_score, 4),
        })
        print(f"\n--- {qid} ---")
        print(f"Q: {question}")
        print(f"Retrieved: {metrics.num_retrieved} chunks (avg score: {metrics.avg_score:.4f})")
        print(f"A: {answer[:300]}{'...' if len(answer) > 300 else ''}")
        print(f"Sources: {sources}")

    # Save JSON (for plotting or later analysis)
    results_path = out_dir / "validation_results.json"
    with open(results_path, "w") as f:
        json.dump({"queries": results}, f, indent=2)
    print(f"\nResults saved to {results_path}")

    # Short text report
    report_path = out_dir / "validation_report.txt"
    with open(report_path, "w") as f:
        f.write("Validation Report – AI Leadership Insight Agent\n")
        f.write("=" * 50 + "\n\n")
        for r in results:
            f.write(f"[{r['id']}]\nQ: {r['question']}\n")
            f.write(f"Retrieved: {r['num_retrieved']} chunks, avg_score={r['avg_score']}\n")
            f.write(f"A: {r['answer']}\nSources: {r['sources']}\n\n")
    print(f"Report saved to {report_path}")

    if do_plot:
        try:
            _plot_validation(results, out_dir)
        except Exception as e:
            logging.warning("Could not generate plot: %s", e)


def _plot_validation(results: list[dict], out_dir: Path) -> None:
    """Bar chart: num_retrieved and avg_score per query."""
    import matplotlib.pyplot as plt
    import numpy as np

    ids = [r["id"] for r in results]
    num_retrieved = [r["num_retrieved"] for r in results]
    avg_scores = [r["avg_score"] for r in results]

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8, 6))
    x = np.arange(len(ids))
    width = 0.35
    ax1.bar(x - width / 2, num_retrieved, width, label="Chunks retrieved")
    ax1.set_ylabel("Count")
    ax1.set_title("Retrieval: chunks per query")
    ax1.set_xticks(x)
    ax1.set_xticklabels(ids, rotation=15, ha="right")
    ax1.legend()

    ax2.bar(x, avg_scores, width, color="orange", label="Avg similarity score")
    ax2.set_ylabel("Score")
    ax2.set_xlabel("Query ID")
    ax2.set_title("Retrieval: average similarity score per query")
    ax2.set_xticks(x)
    ax2.set_xticklabels(ids, rotation=15, ha="right")
    ax2.legend()

    plt.tight_layout()
    plot_path = out_dir / "validation_plot.png"
    plt.savefig(plot_path, dpi=120)
    plt.close()
    print(f"Plot saved to {plot_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run validation set for Leadership Agent")
    parser.add_argument("--config", "-c", type=str, default=None, help="Path to config file")
    parser.add_argument("--out-dir", type=str, default=None, help="Output directory (default: validation/output)")
    parser.add_argument("--plot", action="store_true", help="Generate bar chart of retrieval metrics")
    args = parser.parse_args()
    out_dir = Path(args.out_dir) if args.out_dir else None
    run_validation(config_path=args.config, out_dir=out_dir, do_plot=args.plot)


if __name__ == "__main__":
    main()
