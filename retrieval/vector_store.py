"""Vector store abstraction for storing and querying embeddings."""

from abc import ABC, abstractmethod
from typing import Any


class VectorStore(ABC):
    """Interface for add and query operations."""

    @abstractmethod
    def add(
        self,
        texts: list[str],
        embeddings: list[list[float]],
        metadatas: list[dict[str, Any]],
        ids: list[str],
    ) -> None:
        """Insert or upsert (text, embedding, metadata) with given ids."""
        pass

    @abstractmethod
    def query(
        self,
        query_embedding: list[float],
        top_k: int = 5,
        min_score: float | None = None,
    ) -> list[dict[str, Any]]:
        """Return top_k results with keys: text, metadata, score (if available)."""
        pass


class ChromaVectorStore(VectorStore):
    """ChromaDB-backed vector store."""

    def __init__(
        self,
        persist_directory: str,
        collection_name: str = "leadership_docs",
        embedding_dimension: int | None = None,
    ) -> None:
        import chromadb
        from chromadb.config import Settings
        self._client = chromadb.PersistentClient(
            path=persist_directory,
            settings=Settings(anonymized_telemetry=False),
        )
        self._collection = self._client.get_or_create_collection(name=collection_name)

    def add(
        self,
        texts: list[str],
        embeddings: list[list[float]],
        metadatas: list[dict[str, Any]],
        ids: list[str],
    ) -> None:
        safe_metadatas = []
        for m in metadatas:
            safe = {}
            for k, v in m.items():
                if isinstance(v, int):
                    safe[k] = v
                elif isinstance(v, str):
                    safe[k] = v[:65535] if len(v) > 65535 else v  # Chroma metadata length limit
                else:
                    safe[k] = v
            safe_metadatas.append(safe)
        self._collection.upsert(
            ids=ids,
            embeddings=embeddings,
            documents=texts,
            metadatas=safe_metadatas,
        )

    def query(
        self,
        query_embedding: list[float],
        top_k: int = 5,
        min_score: float | None = None,
    ) -> list[dict[str, Any]]:
        result = self._collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            include=["documents", "metadatas", "distances"],
        )
        documents = result["documents"][0] if result["documents"] else []
        metadatas = result["metadatas"][0] if result["metadatas"] else []
        distances = result["distances"][0] if result.get("distances") else [0.0] * len(documents)

        out = []
        for doc, meta, dist in zip(documents, metadatas, distances):
            score = 1.0 / (1.0 + dist) if dist is not None else 1.0
            if min_score is not None and score < min_score:
                continue
            meta = meta or {}
            meta["score"] = score
            out.append({"text": doc, "metadata": meta, "score": score})
        return out


def get_vector_store(config: dict[str, Any], embedding_dimension: int | None = None) -> VectorStore:
    """Factory: return vector store from config."""
    vs_cfg = config.get("vector_store", {})
    store_type = vs_cfg.get("type", "chroma")
    persist_dir = vs_cfg.get("persist_directory", "./data/chroma_db")
    collection = vs_cfg.get("collection_name", "leadership_docs")

    if store_type == "chroma":
        return ChromaVectorStore(persist_dir, collection, embedding_dimension)
    raise ValueError(f"Unknown vector_store type: {store_type}")
