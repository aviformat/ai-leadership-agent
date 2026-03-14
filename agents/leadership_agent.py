"""Leadership Insight Agent: RAG over company documents using LangGraph."""

import logging
from typing import Any

from agents.graph import build_leadership_graph

logger = logging.getLogger(__name__)


class LeadershipInsightAgent:
    """
    AI agent that answers leadership questions about the organization's
    current working, performance, and status using internal documents.

    Uses LangGraph: retrieve relevant chunks -> generate concise, factual answer.
    """

    def __init__(self, config: dict[str, Any]) -> None:
        self.config = config
        self._graph = build_leadership_graph(config)

    def answer(self, question: str) -> dict[str, Any]:
        """
        Run the graph: retrieve -> generate.
        Returns dict with keys: answer, sources (list of source_id for citation).
        """
        initial: dict[str, Any] = {"question": question}
        result = self._graph.invoke(initial)
        return {
            "answer": result.get("answer", "Insufficient information in the documents."),
            "sources": result.get("sources", []),
        }
