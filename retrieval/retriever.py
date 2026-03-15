"""Retriever: embed query and fetch ranked chunks from the vector store."""

from dataclasses import dataclass
from typing import Any

from retrieval.embeddings import get_embedding_model
from retrieval.vector_store import get_vector_store


@dataclass
class RetrievedChunk:
    """A single retrieved chunk with text and metadata."""
    text: str
    source_id: str
    chunk_index: int
    score: float
    metadata: dict[str, Any]


class Retriever:
    """Encapsulates embedding model and vector store for retrieval."""

    def __init__(self, config: dict[str, Any]) -> None:
        self.config = config
        self._embed_model = get_embedding_model(config)
        self._vector_store = get_vector_store(config, self._embed_model.dimension)
        retrieval_cfg = config.get("retrieval", {})
        self.top_k = retrieval_cfg.get("top_k", 5)
        self.similarity_threshold = retrieval_cfg.get("similarity_threshold")

    def retrieve(
        self,
        query: str,
        top_k: int | None = None,
        similarity_threshold: float | None = None,
    ) -> list[RetrievedChunk]:
        """Return top-k chunks for the query. Optional overrides for multi-step RAG (e.g. broader second retrieval)."""
        k = top_k if top_k is not None else self.top_k
        threshold = similarity_threshold if similarity_threshold is not None else self.similarity_threshold
        query_embedding = self._embed_model.embed([query])[0]
        raw = self._vector_store.query(
            query_embedding,
            top_k=k,
            min_score=threshold,
        )
        chunks = []
        for r in raw:
            meta = r.get("metadata", {})
            chunks.append(RetrievedChunk(
                text=r["text"],
                source_id=meta.get("source_id", "unknown"),
                chunk_index=meta.get("chunk_index", 0),
                score=r.get("score", 0.0),
                metadata=meta,
            ))
        return chunks
