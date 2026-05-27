"""DeepSeek client wrapper for mini-ars live agents.

DeepSeek is OpenAI-compatible. We use the openai SDK with base_url override.

env vars:
  DEEPSEEK_API_KEY    your API key from platform.deepseek.com (required)
  DEEPSEEK_MODEL      default model (optional; defaults to deepseek-chat)
  DEEPSEEK_BASE_URL   API base (optional; defaults to https://api.deepseek.com/v1)
"""
from __future__ import annotations

import json
import os
from typing import Any

try:
    from openai import OpenAI
except ImportError as e:  # pragma: no cover
    raise RuntimeError(
        "openai package not installed. Run: pip install openai"
    ) from e


_client: OpenAI | None = None

DEFAULT_MODEL = os.environ.get("DEEPSEEK_MODEL", "deepseek-chat")
DEFAULT_BASE_URL = os.environ.get("DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1")


def get_client() -> OpenAI:
    """Lazily construct and cache the DeepSeek (OpenAI-compatible) client."""
    global _client
    if _client is not None:
        return _client
    api_key = os.environ.get("DEEPSEEK_API_KEY")
    if not api_key:
        raise RuntimeError(
            "DEEPSEEK_API_KEY env var not set. "
            "Get a key at https://platform.deepseek.com → API keys."
        )
    _client = OpenAI(api_key=api_key, base_url=DEFAULT_BASE_URL)
    return _client


def complete(
    system_prompt: str,
    user_message: str,
    *,
    model: str = DEFAULT_MODEL,
    json_mode: bool = True,
    temperature: float = 0.2,
    max_tokens: int = 4000,
) -> str:
    """Call the LLM; return the assistant's text response."""
    client = get_client()
    kwargs: dict[str, Any] = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ],
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    if json_mode:
        kwargs["response_format"] = {"type": "json_object"}
    resp = client.chat.completions.create(**kwargs)
    return resp.choices[0].message.content or ""


def complete_json(
    system_prompt: str,
    user_message: str,
    **kwargs,
) -> dict | list:
    """Call the LLM in JSON mode; parse and return the dict/list."""
    text = complete(system_prompt, user_message, json_mode=True, **kwargs)
    return json.loads(text)
