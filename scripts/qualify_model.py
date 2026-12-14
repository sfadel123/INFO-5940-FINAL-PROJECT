"""Probe a local, already provisioned Ollama model using synthetic inputs."""

import argparse
import json
import time
from pathlib import Path
from urllib.error import URLError
from urllib.request import Request, urlopen


CASES = Path(__file__).resolve().parents[1] / "tests/fixtures/model_qualification.json"


def validate(case, value):
    if not isinstance(value, dict):
        return False
    if "expected" in case:
        return value == case["expected"]
    records = value.get(case["list_key"])
    if not isinstance(records, list) or len(records) != case["count"]:
        return False
    if case["list_key"] == "queries":
        return all(isinstance(query, str) and query.strip() for query in records)
    if case["list_key"] == "activities":
        return all(isinstance(item, dict) and item.get("evidence_id") in case["evidence_ids"] for item in records)
    if not all(isinstance(item, dict) for item in records):
        return False
    if sorted(str(item.get("lodging_id")) for item in records) != sorted(case["lodging_ids"]):
        return False
    expected_days = [{"day": day, "evidence_id": f"E{day}"} for day in range(1, 11)]
    return all(item.get("days") == expected_days for item in records)


def ten_day_schema(lodging_ids):
    def object_schema(properties):
        return {
            "type": "object",
            "properties": properties,
            "required": list(properties),
            "additionalProperties": False,
        }

    def fixed_array(items, count):
        return {"type": "array", "items": items, "minItems": count, "maxItems": count}

    day = object_schema({
        "day": {"type": "integer", "minimum": 1, "maximum": 10},
        "evidence_id": {"type": "string", "enum": [f"E{i}" for i in range(1, 11)]},
    })
    variant = object_schema({
        "lodging_id": {"type": "string", "enum": lodging_ids},
        "days": fixed_array(day, 10),
    })
    return object_schema({"variants": fixed_array(variant, 3)})


def main():
    cases = json.loads(CASES.read_text())
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=[case["name"] for case in cases])
    options = parser.parse_args()
    if validate(cases[0], {"days": "three"}):
        raise RuntimeError("Malformed response accepted")
    print("Synthetic malformed response rejected")
    if options.case:
        cases = [case for case in cases if case["name"] == options.case]
    deadline = time.monotonic() + 300
    failures = 0
    for case in cases:
        started = time.monotonic()
        if started >= deadline:
            print("Qualification deadline reached before remaining cases")
            return 1
        payload = {
            "model": "qwen3:4b",
            "messages": [{"role": "user", "content": case["instruction"] + " Return only a JSON object."}],
            "response_format": {"type": "json_object"},
            "stream": False,
            "max_tokens": 8192,
        }
        if case["name"] == "ten_day_variants":
            payload["messages"][0]["content"] = (
                case["instruction"]
                + " Sort each days array by numeric day in exact ascending order: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10."
                + " Every variant must use this same order. Return only a JSON object."
            )
            payload["reasoning_effort"] = "none"
            payload["response_format"] = {
                "type": "json_schema",
                "json_schema": {
                    "name": "variants",
                    "strict": True,
                    "schema": ten_day_schema(case["lodging_ids"]),
                },
            }
        request = Request(
            "http://127.0.0.1:11434/v1/chat/completions",
            json.dumps(payload).encode(),
            {"Content-Type": "application/json"},
        )
        try:
            with urlopen(request, timeout=min(120, deadline - started)) as response:
                envelope = json.loads(response.read(256 * 1024))
            content = envelope["choices"][0]["message"]["content"]
            if len(content.encode()) > 64 * 1024:
                raise ValueError("Structured output exceeded its limit")
            value = json.loads(content)
            ok = validate(case, value)
            if not ok:
                print(f"Synthetic response: {json.dumps(value)[:1000]}")
            failures += not ok
            print(f"{case['name']}: {'pass' if ok else 'validation failed'} in {time.monotonic() - started:.2f}s")
        except URLError as exc:
            print(f"{case['name']}: local endpoint unavailable: {exc.reason}")
            return 1
        except (KeyError, IndexError, AttributeError, TypeError, ValueError, TimeoutError) as exc:
            failures += 1
            print(f"{case['name']}: failed ({type(exc).__name__}) in {time.monotonic() - started:.2f}s")
    return int(failures > 0)


if __name__ == "__main__":
    raise SystemExit(main())
