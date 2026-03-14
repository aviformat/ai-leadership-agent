"""
LangGraph definition for the Leadership Insight Agent.

Graph: START -> retrieve -> generate -> END
State carries question, retrieved chunks, context, answer, and sources.
"""

import logging
from typing import Any, TypedDict

from langgraph.graph import END, START, StateGraph

from retrieval.retriever import Retriever, RetrievedChunk

logger = logging.getLogger(__name__)


class LeadershipState(TypedDict):
    """State for the leadership RAG graph."""

    question: str
    retrieved_chunks: list[dict[str, Any]]
    context: str
    answer: str
    sources: list[str]


def _chunk_to_dict(c: RetrievedChunk) -> dict[str, Any]:
    return {
        "text": c.text,
        "source_id": c.source_id,
        "chunk_index": c.chunk_index,
        "score": c.score,
    }


def create_retrieve_node(retriever: Retriever):
    """Return a node function that retrieves relevant chunks and sets context."""

    def retrieve_node(state: LeadershipState) -> dict[str, Any]:
        question = state["question"]
        chunks = retriever.retrieve(question)
        if not chunks:
            logger.info("No chunks retrieved for question")
            return {
                "retrieved_chunks": [],
                "context": "",
                "sources": [],
            }
        context = "\n\n".join(
            f"[Source: {c.source_id}]\n{c.text}" for c in chunks
        )
        return {
            "retrieved_chunks": [_chunk_to_dict(c) for c in chunks],
            "context": context,
            "sources": list({c.source_id for c in chunks}),
        }

    return retrieve_node


def create_generate_node(llm_client: Any, load_prompt_fn: Any):
    """Return a node function that generates a concise, factual answer from context."""

    def generate_node(state: LeadershipState) -> dict[str, Any]:
        if not state.get("context"):
            return {"answer": "Insufficient information in the documents."}
        prompt_text = load_prompt_fn(
            "rag_leadership",
            context=state["context"],
            question=state["question"],
        )
        messages = [{"role": "user", "content": prompt_text}]
        answer = llm_client.complete(messages)
        return {"answer": answer.strip()}

    return generate_node


def build_leadership_graph(config: dict[str, Any]):
    """
    Build and compile the LangGraph for the Leadership Insight Agent.
    Returns a compiled graph that can be invoked with {"question": "..."}.
    """
    from llm.client import get_llm_client
    from llm.prompts.templates import load_prompt

    retriever = Retriever(config)
    llm = get_llm_client(config)

    builder = StateGraph(LeadershipState)
    builder.add_node("retrieve", create_retrieve_node(retriever))
    builder.add_node("generate", create_generate_node(llm, load_prompt))
    builder.add_edge(START, "retrieve")
    builder.add_edge("retrieve", "generate")
    builder.add_edge("generate", END)

    return builder.compile()
