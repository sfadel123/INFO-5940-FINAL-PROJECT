"""Manual iCalendar export with UTF-8 content line folding."""
from datetime import datetime, timezone

from ..application.trip_views import public_link


def text(value):
    return (value.replace("\\", "\\\\").replace("\r\n", "\n").replace("\r", "\n")
            .replace("\n", "\\n").replace(",", "\\,").replace(";", "\\;"))


def fold(line):
    part = ""
    for char in line:
        if len((part + char).encode()) > 75:
            yield part
            part = " "
        part += char
    yield part


def utc(instant):
    if instant.utcoffset() is None:
        raise ValueError("Missing time zone")
    return instant.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def render(view):
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Travel Planner//EN"]
    stamp = utc(datetime.now(timezone.utc))
    for item in view["activities"]:
        title = ("Sample: " if view["sample"] else "") + item["title"]
        lines.extend(["BEGIN:VEVENT", "UID:" + text(item["uid"]) + "@travel.invalid",
                      "SEQUENCE:" + str(int(item["sequence"])), "DTSTAMP:" + stamp,
                      "DTSTART:" + utc(datetime.fromisoformat(item["start"])),
                      "DTEND:" + utc(datetime.fromisoformat(item["end"])),
                      "SUMMARY:" + text(title), "LOCATION:" + text(view["destination"]),
                      "DESCRIPTION:Local zone " + text(view["zone"]) + ". Check venue hours. " + text(item.get("context_note", ""))])
        url = public_link(item["url"])
        if url:
            lines.append("URL:" + url)
        lines.append("END:VEVENT")
    lines.append("END:VCALENDAR")
    return "".join(part + "\r\n" for line in lines for part in fold(line))
