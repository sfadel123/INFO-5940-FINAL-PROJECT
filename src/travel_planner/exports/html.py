"""Offline organizer preview with no remote resources."""
from datetime import datetime
from html import escape
from zoneinfo import ZoneInfo

from ..application.trip_views import public_link


def render(view):
    zone = ZoneInfo(view["zone"])
    title = escape(view["destination"])
    parts = ['<!doctype html><html lang="en"><meta charset="utf-8">',
             '<meta name="viewport" content="width=device-width,initial-scale=1">',
             f'<title>{title} itinerary</title>',
             '<style>body{max-width:42rem;margin:auto;padding:2em;font:1rem/1.6 system-ui;color:#153937}'
             'article{border-top:1px solid #abc;padding:1em 0}a{color:#145750}</style>',
             f'<h1>{title}</h1>', f'<p>{escape(view["start"])} to {escape(view["end"])} · {escape(view["zone"])}</p>',
             '<p>Fictional sample</p>' if view["sample"] else '<p>Suggested times. Check opening hours and availability.</p>']
    if view.get("completed"):
        parts.append("<p>Traveler marked this trip completed.</p>")
    for item in view["activities"]:
        start, end = (datetime.fromisoformat(item[k]).astimezone(zone) for k in ("start", "end"))
        cost = "Cost unverified" if item["cost"] is None else f'Estimated party cost USD {escape(str(item["cost"]))}'
        parts.append(f'<article><strong>{escape(item["title"])}</strong><br>'
                     f'{start:%Y-%m-%d %I:%M %p} to {end:%I:%M %p}<br>{cost}')
        if item.get("context_note"):
            parts.append("<p>" + escape(item["context_note"]) + "</p>")
        if item.get("visited"):
            parts.append(" · Traveler reported visiting")
        url = public_link(item["url"])
        if url:
            parts.append(f' · <a rel="noreferrer" href="{escape(url)}">Venue source</a>')
        parts.append('</article>')
    return ''.join(parts) + '</html>'
