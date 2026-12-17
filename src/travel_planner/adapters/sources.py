"""Normalize provider snippets as unverified source references."""

from ipaddress import ip_address
from urllib.parse import urlsplit, urlunsplit


def collect_sources(results, *, snippet_limit=1600):
    sources = {}
    for result in results:
        if not isinstance(result, dict):
            continue
        title, url, snippet = (result.get(key) for key in ("title", "url", "content"))
        if not all(isinstance(value, str) and value.strip() for value in (title, url, snippet)):
            continue
        if len(url) > 2048 or any(ord(char) <= 32 or char == "\\" for char in url):
            continue
        try:
            parsed = urlsplit(url)
            if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
                continue
            host = parsed.hostname.rstrip(".")
            try:
                address = ip_address(host)
            except ValueError:
                if "." not in host or host.endswith((".local", ".localhost", ".internal", ".test", ".invalid")):
                    continue
            else:
                if not address.is_global:
                    continue
            key = urlunsplit(("https", parsed.netloc.lower(), parsed.path.rstrip("/"), parsed.query, ""))
        except ValueError:
            continue
        sources.setdefault(key, {"title": title.strip()[:180], "url": key, "snippet": snippet.strip()[:snippet_limit]})
    return list(sources.values())


def source_excerpt(value, snippet):
    """Return an exact source excerpt, with whitespace normalized for display."""
    if not isinstance(value, str):
        return None
    excerpt = " ".join(value.split())
    if 8 <= len(excerpt) <= 160 and excerpt in " ".join(snippet.split()):
        return excerpt
    return None
