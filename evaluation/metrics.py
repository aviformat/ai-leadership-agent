"""Metrics for retrieval and RAG evaluation."""

from dataclasses import dataclass
from typing import Any


@dataclass
class RetrievalMetrics:
    """Result of retrieval evaluation."""
    num_retrieved: int
    avg_score: float
    min_score: float
    max_score: float


def compute_retrieval_metrics(
    chunks: list[Any],
    score_attr: str = "score",
) -> RetrievalMetrics:
    """
    Compute simple retrieval stats from a list of retrieved chunks
    that have a score attribute or dict key.
    """
    if not chunks:
        return RetrievalMetrics(num_retrieved=0, avg_score=0.0, min_score=0.0, max_score=0.0)
    scores = []
    for c in chunks:
        s = getattr(c, score_attr, None) or (c.get(score_attr) if isinstance(c, dict) else 0.0)
        scores.append(float(s))
    return RetrievalMetrics(
        num_retrieved=len(scores),
        avg_score=sum(scores) / len(scores),
        min_score=min(scores),
        max_score=max(scores),
    )


def format_citation_score(sources: list[str], expected_sources: list[str] | None = None) -> float:
    """
    Fraction of returned sources that are in the set of expected (ground-truth) sources.
    If expected_sources is None, returns 1.0 when any source is present, else 0.0.
    """
    if not sources:
        return 0.0
    if expected_sources is None:
        return 1.0 if sources else 0.0
    expected = set(expected_sources)
    hits = sum(1 for s in sources if s in expected)
    return hits / len(expected) if expected else 0.0
