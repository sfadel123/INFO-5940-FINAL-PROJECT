"""Bounded access to the approved travel search provider."""

import json
from math import ceil
from time import monotonic
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener


class SearchError(RuntimeError):
    """The search provider could not supply evidence."""


class AccessDenied(SearchError):
    """Authentication failures must not trigger retries or cached success."""


class ProviderUnavailable(SearchError):
    """A provider failure can fall back to recent, owner-scoped travel evidence."""


class SearchRateLimited(ProviderUnavailable):
    """Do not retry this request until the provider cooldown ends."""


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class TavilySearch:
    def __init__(self, api_key: str | None = None, *, keyless: bool = False):
        from ..tavily_config import ConfigurationError, load_key, validate_key
        if api_key is None and not keyless:
            api_key, _ = load_key()
        if keyless and api_key is not None:
            raise ConfigurationError("Conflicting Tavily configuration.")
        if not keyless and not api_key:
            raise ConfigurationError("Tavily credentials missing. Run scripts/configure_tavily.py.")
        self._key = None if keyless else validate_key(api_key)
        self.mode = "keyless" if keyless else "authenticated"
        self.last_result = "untested"
        self._retry_at = 0.0
        self._opener = build_opener(NoRedirect())

    def verify_authentication(self) -> None:
        """Check account access without a search or returning account details."""
        if self.mode != "authenticated":
            raise AccessDenied("An authenticated Tavily configuration is required.")
        self._check_cooldown()
        request = Request("https://api.tavily.com/usage",
                          headers={"Authorization": "Bearer " + self._key})
        try:
            with self._opener.open(request, timeout=30) as response:
                data = json.loads(response.read(65537))
                if response.status != 200 or not isinstance(data, dict) or not all(
                    isinstance(data.get(field), dict) for field in ("key", "account")
                ):
                    raise ValueError
        except HTTPError as exc:
            exc.close()
            if exc.code in (401, 403):
                raise AccessDenied("Tavily denied account access.") from None
            raise SearchError(f"Tavily authentication check returned HTTP {exc.code}.") from None
        except (OSError, ValueError):
            raise SearchError("Tavily account access could not be verified.") from None

    def search(self, query: str, *, limit: int, timeout: float) -> list:
        self._check_cooldown()
        self.last_result = "failed"
        payload = {
            "query": query, "search_depth": "basic", "max_results": limit,
            "auto_parameters": False, "include_answer": False, "include_raw_content": False,
        }
        headers = {"Content-Type": "application/json"}
        if self._key:
            headers["Authorization"] = "Bearer " + self._key
        else:
            headers["X-Tavily-Access-Mode"] = "keyless"
        request = Request("https://api.tavily.com/search", json.dumps(payload).encode(), headers)
        try:
            with self._opener.open(request, timeout=min(timeout, 30)) as response:
                body = response.read(262145)
            if len(body) > 262144:
                raise ValueError("Search response too large")
            results = json.loads(body)["results"]
            if not isinstance(results, list):
                raise ValueError("Invalid search results")
            self.last_result = "success"
            return results[:limit]
        except HTTPError as exc:
            exc.close()
            if exc.code == 429:
                self.last_result = "rate-limited"
                try:
                    delay = int((exc.headers or {}).get("Retry-After", "60"))
                except ValueError:
                    delay = 60
                self._retry_at = monotonic() + max(1, delay)
                self._check_cooldown()
            if exc.code in (401, 403) and not self._key:
                raise ProviderUnavailable("Tavily declined keyless search. Your trip details are still here.") from exc
            if exc.code in (401, 403):
                self.last_result = "denied"
                raise AccessDenied("Tavily denied access. Check the API key and account permissions.") from None
            raise ProviderUnavailable("Travel search is unavailable. Try again later.") from exc
        except (URLError, OSError) as exc:
            raise ProviderUnavailable("I couldn’t reach Tavily. Your trip details are still here. Try building again.") from exc
        except (ValueError, KeyError, TypeError) as exc:
            raise ProviderUnavailable("Tavily returned an unreadable response. Your trip details are still here.") from exc

    def _check_cooldown(self):
        seconds = ceil(self._retry_at - monotonic())
        if seconds > 0:
            minutes = ceil(seconds / 60)
            unit = "minute" if minutes == 1 else "minutes"
            raise SearchRateLimited(
                f"Live search has reached its request limit. Try again in {minutes} {unit}."
            )


class RecordedSearch:
    """Replay synthetic Tavily rows keyed by destination, language and query."""
    mode = "offline"
    last_result = "offline"

    def __init__(self, rows):
        from copy import deepcopy
        self.rows = deepcopy(rows)

    def search(self, query, *, limit, timeout):
        from copy import deepcopy
        if timeout <= 0:
            raise SearchError("Search deadline reached")
        return deepcopy(self.rows.get(query, [])[:limit])
