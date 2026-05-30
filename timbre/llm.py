"""timbre.llm — a tiny provider-agnostic LLM adapter.

Timbre talks to whatever model you configure. No vendor lock-in, no hosted
gateway required. Set one env var and go:

    TIMBRE_PROVIDER   anthropic | openai      (default: anthropic)
    TIMBRE_MODEL      model id                (sensible default per provider)
    ANTHROPIC_API_KEY / OPENAI_API_KEY        your key for the chosen provider

Or pass `provider=` / `model=` to generate() directly.

Only dependency is `requests`. Add another provider by writing one function and
registering it in _PROVIDERS — that's the whole extension surface.
"""
from __future__ import annotations

import os
from typing import Optional

import requests

DEFAULT_MODELS = {
    "anthropic": "claude-sonnet-4-6",
    "openai": "gpt-4o",
}


def _anthropic(prompt: str, system: str, model: str, max_tokens: int, timeout: int) -> str:
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        raise RuntimeError("ANTHROPIC_API_KEY not set")
    r = requests.post(
        "https://api.anthropic.com/v1/messages",
        headers={"x-api-key": key, "anthropic-version": "2023-06-01",
                 "content-type": "application/json"},
        json={"model": model, "max_tokens": max_tokens,
              "system": system or "", "messages": [{"role": "user", "content": prompt}]},
        timeout=timeout,
    )
    r.raise_for_status()
    blocks = r.json().get("content", [])
    return "".join(b.get("text", "") for b in blocks if b.get("type") == "text").strip()


def _openai(prompt: str, system: str, model: str, max_tokens: int, timeout: int) -> str:
    key = os.environ.get("OPENAI_API_KEY")
    if not key:
        raise RuntimeError("OPENAI_API_KEY not set")
    msgs = ([{"role": "system", "content": system}] if system else []) + \
           [{"role": "user", "content": prompt}]
    r = requests.post(
        "https://api.openai.com/v1/chat/completions",
        headers={"Authorization": f"Bearer {key}", "content-type": "application/json"},
        json={"model": model, "max_tokens": max_tokens, "messages": msgs},
        timeout=timeout,
    )
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"].strip()


_PROVIDERS = {"anthropic": _anthropic, "openai": _openai}


def generate(prompt: str, system: str = "", *, provider: Optional[str] = None,
             model: Optional[str] = None, max_tokens: int = 4096,
             timeout: int = 180) -> str:
    """Generate text from the configured (or specified) model. Returns the text."""
    provider = (provider or os.environ.get("TIMBRE_PROVIDER") or "anthropic").lower()
    if provider not in _PROVIDERS:
        raise ValueError(f"unknown provider {provider!r}; have {list(_PROVIDERS)}")
    model = model or os.environ.get("TIMBRE_MODEL") or DEFAULT_MODELS[provider]
    return _PROVIDERS[provider](prompt, system, model, max_tokens, timeout)
