# retrieval

## Purpose of the folder

Provides embedding of text, persistence of vectors, and similarity search. It turns document chunks and user queries into vectors and returns the most relevant chunks for a given query—the core of the RAG “retrieve” step.

## Files inside

| File | Description |
|------|-------------|
| `embeddings.py` | `EmbeddingModel` interface (e.g. `embed(texts)`, `dimension`). `SentenceTransformerEmbedding` implementation. `get_embedding_model(config)` factory. |
| `vector_store.py` | `VectorStore` interface (`add`, `query`). `ChromaVectorStore` implementation (persistent ChromaDB). `get_vector_store(config, embedding_dimension?)` factory. |
| `retriever.py` | `Retriever(config)` wraps the embedding model and vector store. `retrieve(query)` returns a list of `RetrievedChunk` (text, source_id, chunk_index, score, metadata). |
| `__init__.py` | Re-exports `EmbeddingModel`, `get_embedding_model`, `VectorStore`, `get_vector_store`, `Retriever`. |
| `README.md` | This file. |

## How it interacts with the rest of the system

- **Ingestion**: The ingestion pipeline calls `get_embedding_model(config)` and `get_vector_store(config, embedding_dimension)` to create the index. It embeds chunks and uses `vector_store.add(...)`; it does not use the retriever.
- **Agents**: The leadership agent uses `Retriever(config)` and `retriever.retrieve(question)` to get top-k chunks, then passes them to the LLM as context. The agent does not call embeddings or vector_store directly.
- **Config**: Uses `config.retrieval` (embedding_model, top_k, similarity_threshold) and `config.vector_store` (type, persist_directory, collection_name). To swap backends, implement the same interfaces and extend the factories in these files.
