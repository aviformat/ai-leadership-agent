"""Configuration loading from YAML and environment."""

import os
from pathlib import Path
from typing import Any

import yaml


def load_config(config_path: str | None = None) -> dict[str, Any]:
    """
    Load configuration from YAML files and .env.
    Order: .env (loaded first) < default.yaml < local.yaml < CLI config path.
    """
    base = Path(__file__).resolve().parent.parent
    env_path = base / ".env"
    if env_path.exists():
        try:
            from dotenv import load_dotenv
            load_dotenv(env_path)
        except ImportError:
            pass

    config_dir = base / "config"

    default_path = config_dir / "default.yaml"
    if not default_path.exists():
        raise FileNotFoundError(f"Default config not found: {default_path}")

    with open(default_path) as f:
        config: dict[str, Any] = yaml.safe_load(f) or {}

    local_path = config_dir / "local.yaml"
    if local_path.exists():
        with open(local_path) as f:
            local = yaml.safe_load(f) or {}
        _deep_merge(config, local)

    if config_path and Path(config_path).exists():
        with open(config_path) as f:
            override = yaml.safe_load(f) or {}
        _deep_merge(config, override)

    if os.getenv("OPENAI_API_KEY"):
        if "llm" not in config:
            config["llm"] = {}
        config["llm"]["api_key"] = os.getenv("OPENAI_API_KEY")

    return config


def _deep_merge(base: dict[str, Any], override: dict[str, Any]) -> None:
    """Merge override into base in-place. Only merges dicts recursively."""
    for key, value in override.items():
        if key in base and isinstance(base[key], dict) and isinstance(value, dict):
            _deep_merge(base[key], value)
        else:
            base[key] = value
