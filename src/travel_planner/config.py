"""Local runtime configuration."""

import os
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit


@dataclass(frozen=True)
class Settings:
    profile: str
    runtime_path: Path
    app_port: int
    ollama_url: str
    model: str

    @classmethod
    def load(cls) -> "Settings":
        profile = os.getenv("TRAVEL_PROFILE", "dev")
        if profile not in {"dev", "test", "demo", "evaluation"}:
            raise ValueError("Unknown runtime profile")
        url = urlsplit(os.getenv("TRAVEL_OLLAMA_URL", "http://127.0.0.1:11434"))
        if (
            url.scheme != "http"
            or url.hostname not in {"localhost", "127.0.0.1", "::1"}
            or url.username is not None
            or url.password is not None
            or url.path not in {"", "/"}
            or url.query
            or url.fragment
        ):
            raise ValueError("Use a plain loopback Ollama base URL")
        port = int(os.getenv("TRAVEL_APP_PORT", "8000"))
        if not 1 <= port <= 65535:
            raise ValueError("App port must be between 1 and 65535")
        return cls(
            profile,
            Path(".runtime") / profile,
            port,
            url.geturl().rstrip("/"),
            os.getenv("TRAVEL_MODEL", "qwen3:4b"),
        )

HOSTED_MODEL = "gpt-5.4-mini-2026-03-17"


@dataclass(frozen=True)
class ProviderSettings:
    provider: str = "local"

    @classmethod
    def load(cls):
        provider = os.getenv("TRAVEL_INFERENCE_PROVIDER", "local")
        flags = tuple(os.getenv("TRAVEL_HOSTED_" + key, "0")
                      for key in ("ENABLED", "LIVE_TEST"))
        if provider == "local" and flags == ("0", "0"):
            return cls()
        if (provider == "openai" and flags == ("1", "1")
                and os.getenv("TRAVEL_PROFILE") == "evaluation"
                and os.getenv("OPENAI_API_KEY", "").strip()
                and not any(os.getenv("OPENAI_" + key) for key in
                            ("BASE_URL", "LOG", "WEBHOOK_SECRET"))):
            return cls(provider)
        raise ValueError("Invalid or incomplete inference configuration")
