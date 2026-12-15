"""Shared Tavily credential resolution. Never include secret material in diagnostics."""

import os
import stat
import tempfile
from pathlib import Path


class ConfigurationError(RuntimeError):
    pass


def key_path():
    return Path.home() / ".config" / "trotters" / "tavily.key"


def validate_key(value):
    if not value or len(value) > 4096 or not value.isascii() or not value.isprintable() or " " in value:
        raise ConfigurationError("Invalid Tavily credential format. Run scripts/configure_tavily.py.")
    return value


def private(path, *, directory=False):
    info = path.lstat()
    kind = stat.S_ISDIR if directory else stat.S_ISREG
    if not kind(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
        raise ConfigurationError("Unsafe Tavily storage. Require owner-only directory 700 and file 600.")


def save_key(value):
    value = validate_key(value)
    path = key_path()
    path.parent.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    path.parent.mkdir(mode=0o700, exist_ok=True)
    private(path.parent, directory=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        try:
            f.write(value.encode("ascii"))
            f.flush()
            os.fsync(f.fileno())
            os.replace(f.name, path)
        finally:
            Path(f.name).unlink(missing_ok=True)


def load_key():
    if "TAVILY_API_KEY" in os.environ:
        return validate_key(os.environ["TAVILY_API_KEY"].strip()), "environment"
    path = key_path()
    try:
        private(path.parent, directory=True)
        private(path)
        with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW), "rb") as stream:
            data = stream.read(4097)
    except FileNotFoundError:
        return None, "missing"
    except OSError:
        raise ConfigurationError("Cannot read private Tavily configuration.") from None
    if len(data) > 4096 or not data.isascii():
        raise ConfigurationError("Invalid private Tavily configuration.")
    return validate_key(data.decode("ascii").strip()), "private file"


def resolve():
    if os.getenv("TRAVEL_CACHED_ONLY") == "1":
        return None, "cached-only"
    key, source = load_key()
    if key:
        return key, source
    if os.getenv("TRAVEL_TAVILY_KEYLESS") == "1":
        return None, "keyless"
    return None, "missing"
