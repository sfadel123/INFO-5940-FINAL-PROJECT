"""Schedule evidence. A weekly window does not prove ticket availability."""
import re
from datetime import datetime
from ..validation.schedule import visit_slot

SPAN = r"(\d{1,2}[:.]\d\d)\s*(?:to|[-–—])\s*(\d{1,2}[:.]\d\d)"


def window(row, day, service=None):
    value = row.get("hours_quote") or ""
    text = row.get("schedule_evidence", "")
    # Preserve weekday/closure checks independently of the service interval.
    for m in re.finditer(SPAN + r"\s+(until|from)\s+(\d{1,2} [A-Za-z]{3,9})", text, re.I):
        try:
            boundary = datetime.strptime(m[4].split()[0]+" "+m[4].split()[1][:3], "%d %b").date().replace(year=day.year)
        except ValueError:
            continue
        if (day <= boundary if m[3].lower()=="until" else day >= boundary):
            value = re.sub(SPAN, m[1]+"–"+m[2], value) or m[1]+"–"+m[2]
    return value


def allows(row, start, minutes, service):
    body = row.get("schedule_evidence", "")
    last = re.search(r"last (?:admission|entry)\s*(?:at|:)?\s*(\d{1,2}[:.]\d\d)\s*(am|pm)?", body, re.I)
    if last:
        h, m = map(int, last[1].replace(".",":").split(":"))
        if last[2]:
            h = h%12 + 12*(last[2].lower()=="pm")
        if (start.hour,start.minute) > (h,m):
            return False
    if service:
        label = {9:"breakfast",13:"lunch",19:"dinner"}[service]
        found = re.search(r"\b"+label+r"(?: service)?\s*(?:from|:)?\s*"+SPAN+r"(?!\s*[ap]m)",body,re.I)
        if found:
            from datetime import time
            if visit_slot(start.date(), found[0], start.time(), time(22), minutes) != start.time():
                return False
    return True


def mark(row):
    when = datetime.fromisoformat(row["starts_at"])
    value = window(row, when.date())
    # Explicit day support and a parseable interval are needed for this label.
    supported = not re.search("approximately|about|usually|mostly",value,re.I) and re.search(r"\b(?:daily|everyday|mon|tue|wed|thu|fri|sat|sun)",value,re.I) and re.search(SPAN,value,re.I)
    row["hours_checked"] = bool(supported and not row.get("hours_caution") and not row.get("session_times"))
    row["hours_verified"] = bool(row["hours_checked"] and row.get("authoritative_hours"))
