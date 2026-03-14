"""
Document ingestion: extract text using Docling, return structured Document objects.

Uses https://github.com/docling-project/docling for PDF, DOCX, PPTX, XLSX, HTML,
images, and other formats. Plain .txt/.md are read directly for speed.
"""

import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterator

logger = logging.getLogger(__name__)

# Docling handles: PDF, DOCX, PPTX, XLSX, HTML, images, Markdown, etc.
SUPPORTED_EXTENSIONS = [".pdf", ".docx", ".txt", ".md", ".pptx", ".xlsx", ".html", ".htm"]


@dataclass
class Document:
    """Structured document after extraction."""

    id: str
    source_path: Path
    text: str
    file_type: str
    metadata: dict = field(default_factory=dict)

    @property
    def source_id(self) -> str:
        """Identifier for citation (relative path or filename)."""
        return str(self.source_path.name)

    @property
    def character_count(self) -> int:
        return len(self.text)


def load_document(path: Path) -> Document | None:
    """
    Load a single file and return a structured Document, or None if unsupported or empty.
    """
    path = path.resolve()
    if not path.is_file() or path.suffix.lower() not in SUPPORTED_EXTENSIONS:
        return None
    try:
        doc = _extract(path)
        return doc if doc and doc.text.strip() else None
    except Exception as e:
        logger.warning("Failed to load %s: %s", path, e)
        return None


def load_documents(
    docs_path: Path,
    supported_extensions: list[str] | None = None,
) -> Iterator[Document]:
    """
    Load all supported documents under docs_path (file or directory).
    Yields structured Document objects.
    """
    exts = supported_extensions or SUPPORTED_EXTENSIONS
    docs_path = docs_path.resolve()

    if docs_path.is_file():
        doc = load_document(docs_path)
        if doc:
            yield doc
        return

    if not docs_path.is_dir():
        return

    for path in docs_path.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in exts:
            continue
        doc = load_document(path)
        if doc:
            yield doc


def _extract(path: Path) -> Document:
    """Extract text: Docling for binary/structured formats, plain read for .txt/.md."""
    suffix = path.suffix.lower()
    if suffix in (".txt", ".md"):
        text = path.read_text(encoding="utf-8", errors="replace")
        return Document(
            id=path.name,
            source_path=path,
            text=text,
            file_type="txt" if suffix == ".txt" else "md",
            metadata={"encoding": "utf-8"},
        )
    # PDF, DOCX, PPTX, XLSX, HTML, images, etc. via Docling
    from docling.document_converter import DocumentConverter

    converter = DocumentConverter()
    result = converter.convert(str(path))
    text = result.document.export_to_markdown()
    return Document(
        id=path.name,
        source_path=path,
        text=text or "",
        file_type=suffix.lstrip("."),
        metadata={"extractor": "docling"},
    )


def run_document_ingestion(
    docs_path: Path,
    supported_extensions: list[str] | None = None,
) -> list[Document]:
    """
    Document ingestion pipeline: extract text from path, return structured documents.
    """
    return list(load_documents(docs_path, supported_extensions or SUPPORTED_EXTENSIONS))
