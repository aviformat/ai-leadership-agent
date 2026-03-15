"""
LangGraph definition for the Leadership Insight Agent.

Graph: START -> retrieve -> generate -> [conditional]
  - If answer is "Insufficient" and retry_count < 1: rewrite_and_retry -> retrieve -> generate -> END
  - Else: END

State carries question, retrieved chunks, context, answer, sources, and optional retry fields.
"""

import logging
from typing import Any, Literal, TypedDict

from langgraph.graph import END, START, StateGraph

from retrieval.retriever import Retriever, RetrievedChunk

logger = logging.getLogger(__name__)

INSUFFICIENT_PHRASE = "Insufficient information in the documents."
MAX_RETRY = 1


class _LeadershipStateRequired(TypedDict):
    question: str
    retrieved_chunks: list[dict[str, Any]]
    context: str
    answer: str
    sources: list[str]


class LeadershipState(_LeadershipStateRequired, total=False):
    """State for the leadership RAG graph. Optional: retry_count, current_retrieval_question, retrieval_overrides."""

    retry_count: int
    current_retrieval_question: str
    retrieval_overrides: dict[str, Any]


def _chunk_to_dict(c: RetrievedChunk) -> dict[str, Any]:
    return {
        "text": c.text,
        "source_id": c.source_id,
        "chunk_index": c.chunk_index,
        "score": c.score,
    }


def create_retrieve_node(retriever: Retriever):
    """Return a node function that retrieves relevant chunks and sets context. Uses optional overrides for retry (broader search)."""

    def retrieve_node(state: LeadershipState) -> dict[str, Any]:
        query = state.get("current_retrieval_question") or state["question"]
        overrides = state.get("retrieval_overrides") or {}
        top_k = overrides.get("top_k")
        threshold = overrides.get("similarity_threshold")
        chunks = retriever.retrieve(query, top_k=top_k, similarity_threshold=threshold)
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
            return {"answer": INSUFFICIENT_PHRASE}
        prompt_text = load_prompt_fn(
            "rag_leadership",
            context=state["context"],
            question=state["question"],
        )
        messages = [{"role": "user", "content": prompt_text}]
        answer = llm_client.complete(messages)
        return {"answer": answer.strip()}

    return generate_node


def _is_insufficient(answer: str) -> bool:
    """True if the model responded that information was insufficient."""
    if not answer:
        return True
    return INSUFFICIENT_PHRASE.lower() in answer.lower()


def _route_after_generate(state: LeadershipState) -> Literal["rewrite_and_retry", "__end__"]:
    """If answer is insufficient and we have retries left, go to rewrite_and_retry; else end."""
    retry_count = state.get("retry_count", 0)
    answer = state.get("answer", "")
    if _is_insufficient(answer) and retry_count < MAX_RETRY:
        return "rewrite_and_retry"
    return "__end__"


def create_rewrite_and_retry_node(llm_client: Any, load_prompt_fn: Any):
    """Return a node that rewrites the question for a broader second retrieval and sets overrides."""

    def rewrite_node(state: LeadershipState) -> dict[str, Any]:
        question = state["question"]
        prompt_text = load_prompt_fn("rewrite_query", question=question)
        messages = [{"role": "user", "content": prompt_text}]
        rewritten = llm_client.complete(messages)
        rewritten = (rewritten or "").strip().strip('"')
        if not rewritten:
            rewritten = question
        logger.info("Multi-step RAG: rewritten question for retry: %s", rewritten[:80])
        retrieval_cfg = state.get("retrieval_overrides") or {}
        # Broader second retrieval: more chunks, lower threshold
        retrieval_cfg.setdefault("top_k", 20)
        retrieval_cfg.setdefault("similarity_threshold", 0.1)
        return {
            "current_retrieval_question": rewritten,
            "retrieval_overrides": retrieval_cfg,
            "retry_count": state.get("retry_count", 0) + 1,
            "answer": "",  # clear so generate fills it
            "context": "",
            "sources": [],
            "retrieved_chunks": [],
        }

    return rewrite_node


def build_leadership_graph(config: dict[str, Any]):
    """
    Build and compile the LangGraph for the Leadership Insight Agent.
    Supports multi-step RAG: on "Insufficient" answer, rewrites question and retries with broader retrieval.
    Returns a compiled graph that can be invoked with {"question": "..."}.
    """
    from llm.client import get_llm_client
    from llm.prompts.templates import load_prompt

    retriever = Retriever(config)
    llm = get_llm_client(config)

    builder = StateGraph(LeadershipState)
    builder.add_node("retrieve", create_retrieve_node(retriever))
    builder.add_node("generate", create_generate_node(llm, load_prompt))
    builder.add_node("rewrite_and_retry", create_rewrite_and_retry_node(llm, load_prompt))
    builder.add_edge(START, "retrieve")
    builder.add_edge("retrieve", "generate")
    builder.add_conditional_edges("generate", _route_after_generate, {"rewrite_and_retry": "rewrite_and_retry", "__end__": END})
    builder.add_edge("rewrite_and_retry", "retrieve")

    return builder.compile()
