"""Append one AI-DLC interaction from stdin. Reuse the same event ID on retries."""
import argparse
from datetime import datetime, timezone
import fcntl
import os
from pathlib import Path
import re
import sys

LOG = Path(__file__).resolve().parents[1] / "aidlc-docs" / "audit.md"


def append(event, context, raw, action, *, backfill=False, path=LOG):
    if not re.fullmatch(r"[a-zA-Z0-9_-]+", event) or not all(
        field.strip() for field in (context, raw, action)
    ):
        raise ValueError("Use a unique event ID and supply context, input and action.")
    marker = f"<!-- audit-event {event} -->"
    fence = "`" * max([3] + [len(run) + 1 for run in re.findall(r"`+", raw)])
    with path.open("r+b", buffering=0) as log:
        fcntl.flock(log, fcntl.LOCK_EX)
        previous = log.read()
        stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        kind = "Backfill" if backfill else "Interaction"
        note = " Reconstructed from visible conversation order. Original time unavailable." if backfill else ""
        body = (f"**User Input**:\n{fence}text\n{raw}\n{fence}\n\n"
                f"**AI Response**: {action}\n\n**Context**: {context}{note}\n\n{marker}\n").encode()
        if marker.encode() in previous:
            if body not in previous:
                raise ValueError("Event ID already used with different contents")
            return False
        entry = (f"\n\n## {kind} | {context}\n\n**Timestamp**: {stamp} (UTC recording time)\n\n".encode()
                 + body + b"\n---\n")
        with path.open("ab") as out:
            out.write(entry)
            out.flush()
            os.fsync(out.fileno())
        log.seek(len(previous))
        if log.read(len(entry)) != entry:
            raise IOError("Could not verify appended entry")
        return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("event", "context", "action"):
        parser.add_argument(field)
    args = parser.parse_args()
    raw = sys.stdin.buffer.read().decode("utf-8").removesuffix("\n")
    print("Appended" if append(args.event, args.context, raw, args.action) else "Already recorded")
