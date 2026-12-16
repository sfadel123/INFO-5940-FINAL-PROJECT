"""Temporal checks for scheduled activities and meals."""

import re
from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

from ..contracts import Category, ScheduledItem


def validate_schedule(items: list[ScheduledItem], start: date, end: date, zone: str, *, coordinated=False) -> None:
    local_zone = ZoneInfo(zone)
    daily_counts: dict[date, int] = {}
    seen: set[str] = set()
    slots = []
    for item in items:
        if item.start.utcoffset() is None or item.end.utcoffset() is None:
            raise ValueError("Schedule times require an explicit offset")
        if item.item_id in seen:
            raise ValueError("Schedule items must be distinct")
        seen.add(item.item_id)
        local_start = item.start.astimezone(local_zone)
        local_end = item.end.astimezone(local_zone)
        day = local_start.date()
        start_instant = item.start.astimezone(timezone.utc)
        end_instant = item.end.astimezone(timezone.utc)
        if (
            not start <= day <= end
            or local_end.date() != day
            or (not coordinated and (local_start.time() < time(9) or local_end.time() > time(22)))
            or end_instant <= start_instant
            or item.category not in {Category.ACTIVITIES, Category.FOOD}
        ):
            raise ValueError("Schedule item is outside its allowed window")
        if item.category is Category.ACTIVITIES:
            daily_counts[day] = daily_counts.get(day, 0) + 1
            if not coordinated and daily_counts[day] > 4:
                raise ValueError("Schedule at most four activities per day")
        slots.append((start_instant, end_instant, day))
    slots.sort()
    for previous, current in zip(slots, slots[1:]):
        if current[2] == previous[2] and current[0] - previous[1] < timedelta(minutes=15 if coordinated else 30):
            raise ValueError("Insufficient transfer time" if coordinated else "Scheduled items require a thirty-minute buffer")


_WEEKDAYS = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")
_DAY = r"(?:mon(?:days?)?|tue(?:sdays?)?|wed(?:nesdays?)?|thu(?:rsdays?)?|fri(?:days?)?|sat(?:urdays?)?|sun(?:days?)?)"
def closed_on(day, text):
    if not text:
        return False
    month = day.strftime("%B")
    number = f"0?{day.day}" if day.day < 10 else str(day.day)
    date_token = rf"(?:{day.isoformat()}|(?:{month}|{month[:3]})\.?\s+{number}(?:st|nd|rd|th)?|{number}\s+{month})"
    return bool(re.search(rf"\b(?:closed(?: on)?\s+{date_token}|{date_token}\s*:?\s*closed)\b", text, re.I))


def suggested_visit_start(day: date, hours: str | None) -> time | None:
    return visit_slot(day, hours, time(10), time(22), 60)


def visit_slot(day, hours, earliest, latest, minutes):
    """Fit the whole visit inside a day part and any stated opening window."""
    text = (hours or "").casefold().replace("everyday", "daily")
    text = re.sub(r"(?<=\d)\.(?=\d\d\b)", ":", text)
    text = re.sub(r"\b(?:approximately|approx\.?|about)\s+", "", text)
    text = re.sub(r"\bweekdays\b", "monday-friday", text)
    text = re.sub(r"\bweekends\b", "saturday-sunday", text)
    text = re.sub(r"\b(?:lunch|dinner) is from ", "", text)
    text = re.sub(r"\b(on )?(saturdays?|sundays?), it[’']s open from ", r"\2 ", text)
    text = text.replace("monday-friday,", "monday-friday").replace("saturday-sunday,", "saturday-sunday")
    # A sequence of weekday-first lines must not become a trailing-day list.
    text = re.sub(rf"(?i)\b({_DAY})\s*:\s*(?=\d)", r"\1 ", text)
    text = re.sub(rf"(?i)(\d(?:am|pm|:\d\d))\s+(?={_DAY}\s+\d)", r"\1; ", text)
    text = re.sub(r"\b([ap])\s*\.\s*m\.?", r"\1m", text)
    text = re.sub(r"\b(?:through|to)\b|[–—]", "-", text)
    text = re.sub(r"\s*-\s*", "-", text)
    text = re.sub(r"\bfrom\s+", "", text)
    text = re.sub(r"\b(?:lunch|dinner)\s*:?\s*(?=\d)", "", text)
    text = re.sub(r"\bnoon\b", "12:00", text)
    text = re.sub(r"\bmidnight\b", "23:59", text)
    text = re.sub(r"(?<=\d),\s+(?=(?:mon|tue|wed|thu|fri|sat|sun))", " ", text)
    text = re.sub(r"\b(?:closes?|shut) (?:every|on)\b", "closed", text)
    text = re.sub(r"\b(?:closed|except):? (?:on |every )?", "closed ", text)
    if closed_on(day, text):
        return None

    def includes(group):
        for first, last in re.findall(rf"\b({_DAY})(?:-({_DAY}))?\b", group):
            start = _WEEKDAYS.index(first[:3])
            end = _WEEKDAYS.index((last or first)[:3])
            if (day.weekday() - start) % 7 <= (end - start) % 7:
                return True
        return False

    days = rf"{_DAY}(?:-{_DAY})?(?:(?:,\s*(?:and\s+)?|\s+(?:and|&)\s+){_DAY}(?:-{_DAY})?)*"
    text = re.sub(rf"\b({_DAY}),\s*(?=\d)", r"\1 ", text)
    for closure in re.finditer(rf"\bclosed\s+({days})\b|\b({days})\s*:?\s+closed\b", text):
        if includes(closure[1] or closure[2]):
            return None
    for only in re.finditer(rf"\b({days})\s+only\b", text):
        if not includes(only[1]):
            return None
    for availability in re.finditer(rf"\bavailability:\s*({days})\b", text):
        if not includes(availability[1]):
            return None

    def clock(m):
        hour = int(m[1])
        return f"{hour % 12 + (12 if m[3] == 'pm' else 0):02}:{m[2] or '00'}"

    # In a range such as 7:30 to 11:00 p.m. the suffix applies to both endpoints.
    text = re.sub(r"\b(1[012]|[1-9])(:[0-5]\d)?-(1[012]|[1-9])(:[0-5]\d)?\s*(am|pm)\b",
                  lambda m: m[1] + (m[2] or "") + (m[5] if int(m[1]) % 12 < int(m[3]) % 12 else
                  ("am" if m[5] == "pm" else "pm")) + "-" + m[3] + (m[4] or "") + m[5], text)
    text = re.sub(r"\b(1[012]|[1-9])(?:[:.]([0-5]\d))?\s*(am|pm)\b", clock, text)
    text = re.sub(r"(?<=\d)\s+until\s+(?=\d)", "-", text)
    span = r"\d{1,2}:\d\d-\d{1,2}:\d\d"
    periods = rf"{span}(?:(?:,\s*|\s+and\s+){span})*"
    text = re.sub(rf"({periods})\s+({days})\b", r"\2 \1", text)
    windows = []
    for group in re.finditer(rf"\b(daily|{days})\s*:?\s*({periods})", text):
        if group[1] == "daily" or includes(group[1]):
            windows.extend(re.findall(span, group[2]))
    if not windows:
        if re.search(rf"\b(?:daily|{days})\s*:?\s*{span}", text):
            return None
        windows = re.findall(span, text)
        if not windows and re.search(rf"\bopen\s+({days})\b", text):
            if not any(includes(d) for d in re.findall(rf"\bopen\s+({days})\b", text)):
                return None
    for w in windows or [None]:
        start, close = earliest, latest
        if w:
            try:
                opening, closing = (time(*map(int, value.split(":"))) for value in w.split("-"))
            except ValueError:
                continue
            if closing < opening and opening.hour >= 9 and closing.hour <= 6:
                closing = time(23,59)
            start, close = max(start, opening), min(close, closing)
        if datetime.combine(day, start) + timedelta(minutes=minutes) <= datetime.combine(day, close):
            return start
    return None
