"""Read a bounded, dated snapshot of ECB reference rates."""

from datetime import date
from decimal import Decimal, InvalidOperation
from http.client import HTTPException
from urllib.request import build_opener
from xml.etree import ElementTree

from ..adapters.search import NoRedirect

ECB_URL = "https://www.ecb.europa.eu/stats/eurofxref/eurofxref-daily.xml"


def parse_snapshot(body: bytes, today: date) -> tuple[date, dict[str, Decimal]] | None:
    try:
        snapshot, = ElementTree.fromstring(body).findall(".//{*}Cube[@time]")
        day = date.fromisoformat(snapshot.attrib["time"])
        if not 0 <= (today - day).days <= 7:
            return None
        rates = {}
        for node in snapshot.findall("{*}Cube"):
            currency = node.attrib["currency"]
            rate = Decimal(node.attrib["rate"])
            if currency in rates or not rate.is_finite() or rate <= 0:
                return None
            rates[currency] = rate
        return (day, rates) if "USD" in rates else None
    except (ElementTree.ParseError, InvalidOperation, ValueError, KeyError):
        return None


_latest = None


def fetch_snapshot(today: date, timeout: float):
    """Reuse a validated daily feed in this process, never beyond its freshness window."""
    global _latest
    prior = _latest
    if prior and prior[0] == today:
        return prior[0], prior[1].copy()
    fresh = _download(today, timeout)
    if fresh:
        _latest = fresh[0], fresh[1].copy()
        return fresh
    if prior and 0 <= (today-prior[0]).days <= 7:
        return prior[0], prior[1].copy()
    return None


def _download(today: date, timeout: float):
    if timeout <= 0:
        return None
    try:
        with build_opener(NoRedirect()).open(ECB_URL, timeout=min(timeout, 5)) as response:
            body = response.read(65537)
        return parse_snapshot(body, today) if len(body) <= 65536 else None
    except (OSError, HTTPException):
        return None
