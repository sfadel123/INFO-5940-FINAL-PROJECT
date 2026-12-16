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
                and (os.getenv("OPENAI_API_KEY", "").strip() or pilot_key_path().is_file())
                and not any(os.getenv("OPENAI_" + key) for key in
                            ("BASE_URL", "LOG", "WEBHOOK_SECRET"))):
            return cls(provider)
        raise ValueError("Invalid or incomplete inference configuration")


def pilot_key_path():
    return Path.home() / ".config" / "trotters" / "openai.key"


def _project_key(value):
    import re
    if not re.fullmatch(r"sk-proj-[a-zA-Z0-9_-]{20,500}", value):
        raise ValueError("Invalid dedicated project credential")
    return value


def save_pilot_key(value):
    import tempfile
    from .tavily_config import private
    value = _project_key(value)
    path = pilot_key_path()
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    private(path.parent, directory=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        tmp = Path(stream.name)
        try:
            stream.write(value.encode("ascii"))
            stream.flush()
            os.fsync(stream.fileno())
            os.replace(tmp, path)
        finally:
            tmp.unlink(missing_ok=True)


def load_pilot_key():
    from .tavily_config import private
    path = pilot_key_path()
    private(path.parent, directory=True)
    private(path)
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW), "rb") as stream:
        return _project_key(stream.read(512).decode("ascii"))


def require_offline_planner():
    if (os.getenv("TRAVEL_PROFILE") != "evaluation"
            or os.getenv("TRAVEL_OFFLINE_AGENT") != "1"
            or os.getenv("TRAVEL_INFERENCE_PROVIDER", "local") != "local"
            or any(os.getenv("TRAVEL_HOSTED_" + k, "0") != "0" for k in ("ENABLED", "LIVE_TEST"))):
        raise ValueError("The isolated planning evaluation is disabled")
