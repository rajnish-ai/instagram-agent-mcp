from __future__ import annotations
import json
import urllib.error
import urllib.request
from typing import Any
from .config import Settings

class ProviderError(RuntimeError):
    pass

def complete(system_prompt: str, user_prompt: str, settings: Settings) -> str:
    """Call an OpenAI-compatible chat-completions endpoint using the stdlib."""
    if not settings.llm_enabled:
        raise ProviderError(
            "No model provider configured. Set LLM_BASE_URL, LLM_API_KEY and LLM_MODEL, "
            "or use the returned MCP prompt with your host model."
        )
    url = f"{settings.base_url}/chat/completions"
    payload: dict[str, Any] = {
        "model": settings.model,
        "temperature": 0.7,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {settings.api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=settings.timeout) as response:
            data = json.loads(response.read().decode("utf-8"))
        content = data["choices"][0]["message"]["content"]
        if not isinstance(content, str) or not content.strip():
            raise ProviderError("Provider returned an empty response.")
        return content.strip()
    except urllib.error.HTTPError as exc:
        body = exc.read(1200).decode("utf-8", errors="replace")
        raise ProviderError(f"Model provider returned HTTP {exc.code}: {body}") from exc
    except (urllib.error.URLError, TimeoutError, KeyError, IndexError, json.JSONDecodeError) as exc:
        raise ProviderError(f"Model provider request failed: {exc}") from exc
