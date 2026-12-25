from __future__ import annotations
import os
from dataclasses import dataclass

@dataclass(frozen=True)
class Settings:
    server_name: str = os.getenv("MCP_SERVER_NAME", "rajnish-instagram-agent")
    base_url: str = os.getenv("LLM_BASE_URL", "").rstrip("/")
    api_key: str = os.getenv("LLM_API_KEY", "")
    model: str = os.getenv("LLM_MODEL", "gpt-4o-mini")
    timeout: float = float(os.getenv("LLM_TIMEOUT_SECONDS", "45"))

    @property
    def llm_enabled(self) -> bool:
        return bool(self.base_url and self.api_key and self.model)
