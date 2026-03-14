"""Document ingestion: load, chunk, and feed to the retrieval layer."""

from ingestion.document_loader import (
    Document,
    load_document,
    load_documents,
    run_document_ingestion,
    SUPPORTED_EXTENSIONS,
)
from ingestion.chunker import chunk_text, Chunk
from ingestion.pipeline import IngestionPipeline

__all__ = [
    "Document",
    "load_document",
    "load_documents",
    "run_document_ingestion",
    "SUPPORTED_EXTENSIONS",
    "chunk_text",
    "Chunk",
    "IngestionPipeline",
]
