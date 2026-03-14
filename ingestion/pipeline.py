"""Orchestrates document loading, chunking, and indexing into the vector store."""

import logging
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from ingestion.document_loader import load_documents
from ingestion.chunker import chunk_text, Chunk

logger = logging.getLogger(__name__)

# Batch size for embedding to avoid memory spikes and improve throughput
EMBED_BATCH_SIZE = 64


class IngestionPipeline:
    """
    Runs the full ingestion flow: load docs → chunk → embed → store.
    Depends on retrieval layer for embedding and vector store.
    """

    def __init__(self, config: dict[str, Any]) -> None:
        self.config = config
        ingest_cfg = config.get("ingestion", {})
        self.supported_extensions = ingest_cfg.get("supported_extensions", [".pdf", ".docx", ".txt", ".md"])
        self.chunk_size = ingest_cfg.get("chunk_size", 512)
        self.chunk_overlap = ingest_cfg.get("chunk_overlap", 64)

    def run(self, docs_path: Path) -> float:
        """Load documents, chunk, and index into the configured vector store. Returns total seconds."""
        from retrieval.embeddings import get_embedding_model
        from retrieval.vector_store import get_vector_store

        t_total = time.perf_counter()
        print(f"[pipeline] START ingestion for {docs_path}")

        print("[pipeline] Getting embedding model (slow on first run: loads ~80MB model) ...")
        t0 = time.perf_counter()
        embed_model = get_embedding_model(self.config)
        print(f"[pipeline] Embedding model ready in {time.perf_counter() - t0:.2f}s")

        print("[pipeline] Getting vector store ...")
        t0 = time.perf_counter()
        vector_store = get_vector_store(self.config)
        print(f"[pipeline] Vector store ready in {time.perf_counter() - t0:.2f}s")

        print("[pipeline] Loading and chunking documents ...")
        t0 = time.perf_counter()
        all_chunks: list[Chunk] = []
        for doc in load_documents(docs_path, self.supported_extensions):
            chunks = chunk_text(
                doc.text,
                doc.source_id,
                chunk_size=self.chunk_size,
                chunk_overlap=self.chunk_overlap,
            )
            all_chunks.extend(chunks)
            print(f"[pipeline] Chunked {doc.source_id} -> {len(chunks)} chunks")
            logger.info("Chunked %s into %d chunks", doc.source_id, len(chunks))
        print(f"[pipeline] Load+chunk done in {time.perf_counter() - t0:.2f}s, total {len(all_chunks)} chunks")

        if not all_chunks:
            print("[pipeline] No chunks produced, exiting")
            logger.warning("No chunks produced from %s", docs_path)
            return time.perf_counter() - t_total

        texts = [c.text for c in all_chunks]
        indexed_at = datetime.now(timezone.utc).isoformat()
        print(f"[pipeline] Embedding {len(texts)} chunks in batches of {EMBED_BATCH_SIZE} ...")
        t0 = time.perf_counter()
        embeddings = []
        for i in range(0, len(texts), EMBED_BATCH_SIZE):
            batch = texts[i : i + EMBED_BATCH_SIZE]
            embeddings.extend(embed_model.embed(batch))
        print(f"[pipeline] Embed done in {time.perf_counter() - t0:.2f}s")

        metadatas = [
            {
                "source_id": c.source_id,
                "chunk_index": c.chunk_index,
                "start_char": c.start_char,
                "end_char": c.end_char,
                "indexed_at": indexed_at,
            }
            for c in all_chunks
        ]
        ids = [f"{c.source_id}#{c.chunk_index}" for c in all_chunks]
        print(f"[pipeline] Adding {len(ids)} vectors to store ...")
        t0 = time.perf_counter()
        vector_store.add(texts, embeddings, metadatas, ids)
        print(f"[pipeline] Store add done in {time.perf_counter() - t0:.2f}s")

        elapsed = time.perf_counter() - t_total
        print(f"[pipeline] END ingestion in {elapsed:.2f}s total")
        logger.info("Indexed %d chunks into vector store", len(all_chunks))
        return elapsed
