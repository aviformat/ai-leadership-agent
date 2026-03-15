"""
Entry point for the AI Leadership Insight Agent.

Orchestrates ingestion, retrieval, and RAG-based question answering
for leadership-related queries over company documents.
"""

import argparse
import logging
from pathlib import Path

from utils.config import load_config
from utils.logging_config import setup_logging

logger = logging.getLogger(__name__)


def run_ingest(config_path: str | None, docs_path: str) -> None:
    """Ingest documents and populate the vector store."""
    from ingestion.pipeline import IngestionPipeline

    config = load_config(config_path)
    setup_logging(config.get("logging", {}))
    pipeline = IngestionPipeline(config)
    elapsed = pipeline.run(Path(docs_path))
    logger.info("Ingestion complete.")
    print(f"Ingestion completed in {elapsed:.2f}s")


def run_query(config_path: str | None, question: str) -> None:
    """Answer a leadership question using RAG."""
    from agents.leadership_agent import LeadershipInsightAgent

    config = load_config(config_path)
    setup_logging(config.get("logging", {}))
    agent = LeadershipInsightAgent(config)
    response = agent.answer(question)
    print("\n--- Answer ---\n")
    print(response.get("answer", ""))
    # if response.get("sources"):
    #     print("\n--- Sources ---\n")
    #     for s in response["sources"]:
    #         print(f"  - {s}")


def main() -> None:
    parser = argparse.ArgumentParser(description="AI Leadership Insight Agent")
    subparsers = parser.add_subparsers(dest="command", required=True)

    ingest_parser = subparsers.add_parser("ingest", help="Ingest documents into the vector store")
    ingest_parser.add_argument("--config", "-c", type=str, default=None, help="Path to config file")
    ingest_parser.add_argument("docs_path", type=str, help="Path to directory of documents")

    query_parser = subparsers.add_parser("query", help="Ask a leadership question")
    query_parser.add_argument("--config", "-c", type=str, default=None, help="Path to config file")
    query_parser.add_argument("question", type=str, nargs="+", help="Question to ask")
    query_parser.add_argument("--no-print", action="store_true", help="Do not print answer (for scripting)")

    args = parser.parse_args()

    if args.command == "ingest":
        run_ingest(args.config, args.docs_path)
    elif args.command == "query":
        q = " ".join(args.question)
        run_query(args.config, q)


if __name__ == "__main__":
    main()
