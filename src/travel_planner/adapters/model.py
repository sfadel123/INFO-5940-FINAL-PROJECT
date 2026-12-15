"""Bounded, structured model requests to the local Ollama server."""

from __future__ import annotations

import json
from http.client import HTTPConnection, HTTPException
from urllib.parse import urlsplit
from collections.abc import Sequence
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from openai import OpenAI

from ..config import Settings

MODEL_TIMEOUT_SECONDS = 120
MODEL_OUTPUT_TOKENS = 8192
MAX_MODEL_JSON_BYTES = 64 * 1024
MAX_RESPONSE_BYTES = 256 * 1024


class ModelResponseError(RuntimeError):
    """Ollama was unavailable or did not return usable structured output."""


class OllamaModel:
    def __init__(self, settings: Settings, *, client: OpenAI | None = None, direct_local: bool = False):
        self.model = settings.model
        self.client = client
        self.direct_local = direct_local
        self.supports_review = direct_local
        self.output_limit = MODEL_OUTPUT_TOKENS
        self.hosted = False
        self.base_url = f"{settings.ollama_url}/v1"

    def generate(
        self,
        messages: Sequence[dict[str, str]],
        *,
        schema_name: str,
        schema: dict[str, Any],
        remaining_seconds: float,
    ) -> dict[str, Any]:
        if remaining_seconds <= 0:
            raise ModelResponseError("The planning time limit has elapsed.")
        timeout = min(MODEL_TIMEOUT_SECONDS, remaining_seconds)
        payload = {
            "model": self.model,
            "messages": list(messages),
            "reasoning_effort": "none",
            "max_tokens": 400 if schema_name == "day_review" else self.output_limit,
            "response_format": {
                "type": "json_schema",
                "json_schema": {"name": schema_name, "strict": True, "schema": schema},
            },
        }
        if self.direct_local:
            content = self._request_local(payload, timeout)
        else:
            content = self._request_sdk(payload, timeout)
        if not content or len(content.encode("utf-8")) > MAX_MODEL_JSON_BYTES:
            raise ModelResponseError("Ollama returned an empty or oversized response.")
        try:
            value = json.loads(content)
        except json.JSONDecodeError as exc:
            raise ModelResponseError("Ollama returned invalid JSON.") from exc
        if not isinstance(value, dict):
            raise ModelResponseError("Ollama did not return a JSON object.")
        return value


    def _request_sdk(self, payload: dict[str, Any], timeout: float) -> str | None:
        from openai import APIError, OpenAI

        if self.client is None:
            self.client = OpenAI(base_url=self.base_url, api_key="ollama", max_retries=0)
        try:
            response = self.client.with_options(timeout=timeout, max_retries=0).chat.completions.create(**payload)
        except APIError as exc:
            raise ModelResponseError("Ollama did not complete the request.") from exc
        if not response.choices or response.choices[0].finish_reason != "stop":
            raise ModelResponseError("Ollama did not finish a complete response.")
        return response.choices[0].message.content

    def _request_local(self, payload: dict[str, Any], timeout: float) -> str:
        url = urlsplit(self.base_url)
        if url.scheme != "http" or url.hostname not in {"localhost", "127.0.0.1", "::1"}:
            raise ModelResponseError("The sample preview requires a loopback Ollama server.")
        connection = HTTPConnection(url.hostname, url.port, timeout=timeout)
        try:
            connection.request(
                "POST", "/v1/chat/completions", json.dumps(payload),
                {"Content-Type": "application/json"},
            )
            with connection.getresponse() as response:
                if response.status != 200:
                    raise ModelResponseError("Ollama declined the local preview request.")
                body = response.read(MAX_RESPONSE_BYTES + 1)
            if len(body) > MAX_RESPONSE_BYTES:
                raise ModelResponseError("Ollama returned an oversized response.")
            choice = json.loads(body)["choices"][0]
            content = choice["message"]["content"]
            if choice.get("finish_reason") != "stop" or not isinstance(content, str):
                raise ModelResponseError("Ollama did not finish a complete response.")
            return content
        except (OSError, HTTPException, ValueError, KeyError, IndexError, TypeError, AttributeError) as exc:
            raise ModelResponseError("Ollama did not complete the local preview request.") from exc
        finally:
            connection.close()
