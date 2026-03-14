"""Load prompt templates by name. Keeps prompts separate from application logic."""

from pathlib import Path

_PROMPTS_DIR = Path(__file__).resolve().parent


def load_prompt(name: str, **kwargs: str) -> str:
    """
    Load a prompt template by name and optionally format with kwargs.
    Templates are stored as .txt files in llm/prompts/.
    """
    path = _PROMPTS_DIR / f"{name}.txt"
    if not path.exists():
        path = _PROMPTS_DIR / "rag_leadership.txt"
    text = path.read_text(encoding="utf-8")
    if kwargs:
        text = text.format(**kwargs)
    return text
