"""Text chunking for embedding and retrieval."""

import re
from dataclasses import dataclass


@dataclass
class Chunk:
    """A single text chunk with metadata for retrieval."""
    text: str
    source_id: str
    chunk_index: int
    start_char: int
    end_char: int


def chunk_text(
    text: str,
    source_id: str,
    chunk_size: int = 512,
    chunk_overlap: int = 64,
) -> list[Chunk]:
    """
    Split text into overlapping chunks by character count.
    Tries to break on sentence boundaries when possible.
    """
    if chunk_overlap >= chunk_size:
        chunk_overlap = max(0, chunk_size // 4)

    chunks: list[Chunk] = []
    start = 0
    index = 0

    while start < len(text):
        end = min(start + chunk_size, len(text))
        segment = text[start:end]

        if end < len(text):
            break_point = _find_break(segment, chunk_size - chunk_overlap)
            if break_point > 0:
                segment = segment[:break_point]
                end = start + break_point

        segment = segment.strip()
        if segment:
            chunks.append(Chunk(
                text=segment,
                source_id=source_id,
                chunk_index=index,
                start_char=start,
                end_char=start + len(segment),
            ))
            index += 1
            print (f"Chunk {index}: {segment}")

        start = start + len(segment)
        # Only apply overlap when we advanced enough; otherwise we'd move backward and duplicate chunks
        if start < len(text) and len(segment) > chunk_overlap:
            start -= chunk_overlap
        # If segment was empty, advance by 1 to avoid infinite loop
        if segment == "":
            start += 1

    return chunks


def _find_break(segment: str, min_length: int) -> int:
    """Find a good break point (sentence or paragraph) before min_length from end."""
    if len(segment) <= min_length:
        return len(segment)
    search_region = segment[-min_length:] if len(segment) > min_length else segment
    for pattern in [r"[.!?]\s+", r"\n\n+", r"\n"]:
        matches = list(re.finditer(pattern, search_region))
        if matches:
            last = matches[-1]
            break_pos = len(segment) - len(search_region) + last.end()
            if break_pos >= min_length // 2:
                return break_pos
    return len(segment)
