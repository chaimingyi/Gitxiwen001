from __future__ import annotations

import os


def get_openai_client():
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return None
    from openai import OpenAI

    timeout = float(os.getenv("MINDGEAR_OPENAI_TIMEOUT_SECONDS", "120"))
    return OpenAI(api_key=api_key, timeout=timeout)


def get_model() -> str:
    return os.getenv("MINDGEAR_MODEL", "gpt-4.1-mini")


def allow_fallback() -> bool:
    return os.getenv("MINDGEAR_ALLOW_FALLBACK", "false").strip().lower() in {"1", "true", "yes", "on"}
