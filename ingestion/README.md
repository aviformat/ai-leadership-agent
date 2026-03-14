# ingestion

## Purpose of the folder

Takes company documents from disk, turns them into text, chunks the text, and feeds those chunks to the retrieval layer so they can be embedded and stored in the vector database. This is the “write path” into the RAG index.

## Files inside

| File | Description |
|------|-------------|
| `document_loader.py` | Single extractor: **Docling** for PDF, DOCX, PPTX, XLSX, HTML, images, etc.; plain read for .txt/.md. Returns structured `Document` objects. `load_document(path)`, `load_documents(path, exts)`, `run_document_ingestion(path, exts)`. See [docling-project/docling](https://github.com/docling-project/docling). |
| `chunker.py` | `chunk_text(text, source_id, chunk_size, chunk_overlap)` returns list of `Chunk` with source_id, chunk_index, char span. |
| `pipeline.py` | `IngestionPipeline(config).run(docs_path)`: load → chunk → embed in batches (EMBED_BATCH_SIZE) → store. Adds `indexed_at` (ISO UTC) to every chunk metadata. Returns total time in seconds. |
| `__init__.py` | Exposes `Document`, `load_document`, `load_documents`, `run_document_ingestion`, `SUPPORTED_EXTENSIONS`, `chunk_text`, `Chunk`, `IngestionPipeline`. |
| `README.md` | This file. |

## How it interacts with the rest of the system

- **Retrieval**: The pipeline imports `retrieval.embeddings.get_embedding_model` and `retrieval.vector_store.get_vector_store`. It embeds all chunks and calls `vector_store.add(texts, embeddings, metadatas, ids)`. Chunk metadata includes source_id, chunk_index, char span, and indexed_at (ISO UTC timestamp) for citation and auditing.
- **Config**: Reads `config.ingestion` (supported_extensions, chunk_size, chunk_overlap) and passes the full config into retrieval factories.
- **main.py**: The `ingest` command creates `IngestionPipeline(config)` and calls `pipeline.run(docs_path)`. Nothing else in the system writes to the vector store; ingestion is the single entry point for indexing.
