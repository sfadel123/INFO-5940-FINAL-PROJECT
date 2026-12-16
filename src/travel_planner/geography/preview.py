"""Only sourced, owner-authorized public stops cross the lookup boundary."""
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo
import math
import re

from ..application.research import section
from ..application.trip_views import public_link
from .locations import distance_miles


def geography(plan, details, places, forecasts, page=0, routing=None):
    city = details["destination"]
    rows = plan.get("activities", [plan])
    from .locations import PublicPlaces
    eligible = [(i, a) for i, a in enumerate(rows, 1) if public_link(a.get("source_url")) and not a.get("pickup_only")]
    names, common, duplicates = {}, {}, {}
    cache = getattr(places, "cached_exact", lambda *_: None)
    located, pending, addresses = {}, [], {}
    for i, a in eligible:
        source = details.get("evidence", {}).get(a.get("source_id"))
        text = section(a["title"], source)[0] if source else ""
        address = re.search(r"(?im)^\s*address:\s*([^\n|@]{4,90})", text)
        addresses[i] = a.get("venue_address") or (address[1] if address else "")
        names[i] = a.get("canonical_name") or a["title"]
        meeting = a.get("meeting_address")
        if meeting:
            addresses[i] = meeting
        from ..application.venue_record import fold
        key = ("meeting" if meeting else fold(names[i]),fold(addresses[i]))
        if key in common:
            duplicates[i] = common[key]
            continue
        common[key] = i
        if isinstance(places,PublicPlaces):
            hit = places.lookup(names[i],city,cached_only=True,address=addresses[i],meeting=bool(meeting))
        else:
            hit = (cache(names[i], city, address=addresses[i]) if addresses[i] and hasattr(places,"cached_exact")
                   else cache(names[i], city))
        if hit and not hit.get("uncertain"):
            located[i] = hit
        else:
            pending.append((i, a))
    # A page is an explicit operation. Skip cache hits without skipping the next batch.
    # Advance through stable itinerary numbers. A successful earlier lookup
    # must not cause the next operation to skip over unqueried names.
    # Reserve one of the five permitted requests on the first page for a
    # destination lookup and localized names. Keep paging stable across cache hits.
    eligible = [(i,a) for i,a in eligible if i not in duplicates]
    reserve = int(isinstance(places, PublicPlaces))
    pages = max(1, math.ceil((len(eligible) + reserve) / 5))
    offset = (page % pages) * 5 - reserve
    indices = {i for i, _ in eligible[max(0, offset):offset + 5]}
    def passes(i,a):
        yield 0
        if not a.get("meeting_address") and ("(" in names[i] or any(n != names[i] for n in a.get("aliases",[]))):
            yield 1
        if addresses[i] and re.search(r"\d",addresses[i].partition(",")[0]):
            yield 2
    batch = [(i,a) for i,a in pending if i in indices and page//pages in passes(i,a)]
    diagnostics = {i: dict(number=i, attempted=False, status="cached" if i in located else "pending")
                   for i, _ in eligible}
    interrupted = False
    checked = 0
    if reserve and page==0 and batch:
        # Learn city translations from one identified municipality, never a hardcoded alias.
        status = {}
        places.lookup(city,city,diagnostic=status)
        interrupted = status.get("status")=="provider unavailable"
    for i, a in batch:
        if interrupted:
            break
        checked += 1
        kw = {}
        if hasattr(places, "cached_exact"):
            kw = dict(address=addresses[i], alternate=page >= pages)
        if isinstance(places, PublicPlaces):
            kw.update(diagnostic=diagnostics[i],address_only=page>=2*pages,meeting=bool(a.get("meeting_address")),
                      local_names=[n for n in a.get("aliases",[]) if n != names[i]])
        hit = places.lookup(names[i], city, **kw)
        if not hit and diagnostics[i]["status"] == "provider unavailable":
            interrupted = True
            break
        if hit and not hit.get("uncertain"):
            diagnostics[i]["status"] = "located"
            located[i] = hit
        elif diagnostics[i]["status"] == "pending":
            diagnostics[i].update(status="unresolved", attempted=True)
    resolved = len(located)
    for i,original in duplicates.items():
        if original in located:
            located[i] = located[original]
    for i,a in enumerate(rows,1):
        if a.get("pickup_only"):
            diagnostics[i] = dict(number=i, attempted=False, status="hotel pickup · confirm with operator")
    points = [dict(hit, number=i, name=rows[i-1]["title"], meeting_address=rows[i-1].get("meeting_address"),
                   day=rows[i-1]["starts_at"][:10]) for i, hit in sorted(located.items())]
    # Only consult website tags for the requested page, following map consent.
    from time import monotonic
    from ..application.venue_quality import verify
    deadline = monotonic()+8
    for point in points:
        url = point.pop("_website", None)
        row = rows[point["number"]-1]
        cached = located[point["number"]].get("_checked_page")
        point.pop("_checked_page", None)
        if cached and monotonic()-cached[0] < 3600 and not row.get("venue_url"):
            point["checked_website"] = cached[1]
            continue
        if not url or point["number"] not in indices or row.get("venue_url"):
            continue
        candidate = {"title":row["title"]}
        verify([candidate],{},city,deadline,fetch=True,targets=[url])
        if candidate.get("venue_url"):
            point["checked_website"] = candidate["venue_url"]
            located[point["number"]]["_checked_page"] = (monotonic(), candidate["venue_url"])
    first, last = (date.fromisoformat(details[k]) for k in ("start","end"))
    today = datetime.now(ZoneInfo(details["zone"])).date()
    anchor = points[0] if points else cache(city,city)
    if not reserve and not anchor and not interrupted and page == 0 and len(batch)<5 and hasattr(places, "cached_exact"):
        anchor = places.lookup(city,city)
    try:
        weather = (forecasts.get(anchor, details["zone"], first, last) or []) if anchor and forecasts else []
    except (OSError, ValueError, TimeoutError):
        weather = []
    for day in weather:
        if (day.get("rain") or 0) >= 50 or day.get("condition") in ("Rain or drizzle","Thunderstorms","Snow"):
            outdoor = [a["title"] for a in rows if a["starts_at"][:10] == str(day["day"])
                       and a.get("characteristics", {}).get("setting") == "outside"]
            if outdoor:
                day["advice"] = "Consider moving " + ", ".join(outdoor) + " indoors or to a drier day."
    legs = []
    for i, (a,b) in enumerate(zip(rows, rows[1:]),1):
        if a["starts_at"][:10] != b["starts_at"][:10]:
            continue
        gap = int((datetime.fromisoformat(b["starts_at"])-datetime.fromisoformat(a["ends_at"])).total_seconds()/60)
        leg = dict(start=i, end=i+1, gap=gap)
        if i in located and i+1 in located:
            miles = distance_miles(*[(located[n]["latitude"],located[n]["longitude"]) for n in (i,i+1)])
            leg.update(miles=round(miles,2), walk=math.ceil(miles*25))
            if routing is not None:
                # Optional local route engine. No network provider is enabled by default.
                try:
                    origin, destination = [(located[n]["latitude"], located[n]["longitude"]) for n in (i,i+1)]
                    times = routing.minutes(origin, destination, datetime.fromisoformat(a["ends_at"]))
                    routes = {k: math.ceil(v) for k, v in times.items()
                              if k in ("walking", "driving", "transit")
                              and type(v) in (float, int) and 0 < v <= 1440}
                    if routes:
                        leg["routes"] = routes
                except (OSError, ValueError, TypeError, AttributeError):
                    pass
        legs.append(leg)
    center = {k: anchor[k] for k in ("latitude", "longitude")} if anchor else None
    retry_pages = sorted({(step-1)*pages+(idx+reserve)//5 for idx,(i,a) in enumerate(eligible)
                          if i not in located for step in passes(i,a) if step})
    return dict(places=points, center=center, interrupted=interrupted, retry_pages=retry_pages,
                duplicates=duplicates, diagnostics=list(diagnostics.values()), pages=pages, total=len(rows), eligible=len(eligible), resolved=resolved, checked=checked, weather=weather, legs=legs,
                unknown=[f'{i}. {a["title"]}' for i,a in enumerate(rows,1) if i not in located],
                outside_forecast=first > today+timedelta(days=15) or last < today)
