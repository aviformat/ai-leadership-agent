"""Embedding model abstraction for vector search."""

from abc import ABC, abstractmethod
from typing import Any


class EmbeddingModel(ABC):
    """Interface for embedding text into vectors."""

    @abstractmethod
    def embed(self, texts: list[str]) -> list[list[float]]:
        """Return one embedding vector per input text."""
        pass

    @property
    @abstractmethod
    def dimension(self) -> int:
        """Embedding dimension."""
        pass


class SentenceTransformerEmbedding(EmbeddingModel):
    """Uses sentence-transformers for local embeddings."""

    def __init__(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2") -> None:
        import os
        import time
        from pathlib import Path
        project_root = Path(__file__).resolve().parent.parent
        cache_dir = project_root / ".cache" / "huggingface"
        cache_dir.mkdir(parents=True, exist_ok=True)
        os.environ["HF_HOME"] = str(cache_dir)
        os.environ["HUGGINGFACE_HUB_CACHE"] = str(cache_dir / "hub")
        os.environ["TRANSFORMERS_CACHE"] = str(cache_dir)
        print(f"[embeddings] Loading model '{model_name}' ...")
        t0 = time.perf_counter()
        from sentence_transformers import SentenceTransformer
        self._model = SentenceTransformer(model_name, cache_folder=str(cache_dir))
        self._dim = self._model.get_sentence_embedding_dimension()
        print(f"[embeddings] Model loaded in {time.perf_counter() - t0:.2f}s")

    def embed(self, texts: list[str]) -> list[list[float]]:
        import time
        print(f"[embeddings] Encoding {len(texts)} chunks ...")
        t0 = time.perf_counter()
        vectors = self._model.encode(texts, show_progress_bar=False)
        print(f"[embeddings] Encode done in {time.perf_counter() - t0:.2f}s")
        return [v.tolist() for v in vectors]

    @property
    def dimension(self) -> int:
        return self._dim


def get_embedding_model(config: dict[str, Any]) -> EmbeddingModel:
    """Factory: return embedding model from config."""
    retrieval_cfg = config.get("retrieval", {})
    model_name = retrieval_cfg.get("embedding_model", "sentence-transformers/all-MiniLM-L6-v2")
    return SentenceTransformerEmbedding(model_name)
