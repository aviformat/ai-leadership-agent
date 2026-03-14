"""LLM client abstraction with retry logic."""

import logging
from abc import ABC, abstractmethod
from typing import Any

from tenacity import retry, stop_after_attempt, retry_if_exception_type

logger = logging.getLogger(__name__)


class LLMClient(ABC):
    """Interface for completion calls."""

    @abstractmethod
    def complete(self, messages: list[dict[str, str]], **kwargs: Any) -> str:
        """Return the model's reply as a string."""
        pass


class OpenAIClient(LLMClient):
    """OpenAI API client with retries."""

    def __init__(
        self,
        model: str = "gpt-4o-mini",
        temperature: float = 0.2,
        max_tokens: int = 1024,
        api_key: str | None = None,
    ) -> None:
        from openai import OpenAI
        self._client = OpenAI(api_key=api_key)
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens

    @retry(
        stop=stop_after_attempt(3),
        retry=retry_if_exception_type((Exception,)),
        reraise=True,
    )
    def complete(self, messages: list[dict[str, str]], **kwargs: Any) -> str:
        response = self._client.chat.completions.create(
            model=kwargs.get("model", self.model),
            messages=messages,
            temperature=kwargs.get("temperature", self.temperature),
            max_tokens=kwargs.get("max_tokens", self.max_tokens),
        )
        choice = response.choices[0]
        return choice.message.content or ""


def get_llm_client(config: dict[str, Any]) -> LLMClient:
    """Factory: return LLM client from config."""
    llm_cfg = config.get("llm", {})
    provider = llm_cfg.get("provider", "openai")
    if provider == "openai":
        return OpenAIClient(
            model=llm_cfg.get("model", "gpt-4o-mini"),
            temperature=llm_cfg.get("temperature", 0.2),
            max_tokens=llm_cfg.get("max_tokens", 1024),
            api_key=llm_cfg.get("api_key"),
        )
    raise ValueError(f"Unknown LLM provider: {provider}")
