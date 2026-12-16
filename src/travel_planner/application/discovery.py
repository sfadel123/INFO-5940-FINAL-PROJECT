"""Unseeded, source-scoped discovery for the 8.13 rehearsal."""
from decimal import Decimal
import hashlib
import json
import re
import time

from ..adapters.sources import collect_sources
from ..contracts import Inspection, InspectEvidence, Lookup, Passage
from ..currency.costs import display_cents, usd_per_unit
from ..currency.offers import applicable, offers, price_record
from .planning_tools import FixtureTools, TOOLS, outcome
from .research import section, topics
from .trip_views import public_link
from .venue_record import fold

CAPABILITIES = {**TOOLS,
    "research": (Lookup, "Search the destination in the requested language. Page zero starts a query. "
                 "For matched evaluation use page numbers to read the fixed packet."),
    "inspect_venue": (InspectEvidence, "Request a section by source ID and character offset, inspect a candidate "
                      "or nominate a venue using exact passages. Quote every field verbatim. Include the complete "
                      "price line with conditions. Link only the same establishment across listings. Give a short "
                      "traveler-facing reason and use the returned candidate ID.")}


def schema_tools():
    return [dict(type="function",name=name,strict=True,description=description,
                 parameters=contract.model_json_schema()) for name,(contract,description) in CAPABILITIES.items()]


def source_record(raw):
    result = collect_sources([raw])
    if not result or not public_link(result[0]["url"]):
        return None
    row = result[0]
    row["snippet"] = raw["content"].strip()
    return row


def listing_claim(row, claim, prefs, category):
    passage = claim.evidence
    body, kind = section(claim.name,row)
    if not body and claim.name in row["snippet"]:
        kind = "mention"
        body = next(line for line in row["snippet"].splitlines() if claim.name in line)
    if (passage not in body or not fold(claim.name) or
            (claim.name not in passage and claim.name!=row["title"]) or
            any(value and value not in passage for value in
                [claim.address,claim.meeting,claim.hours,claim.price,*claim.aliases])):
        raise ValueError("Unbound listing or field")
    if kind=="mention" and re.search(r"\n|[;•]|\.\s+[A-Z]",passage):
        raise ValueError("Use a single named listing or a dedicated source")
    if claim.includes and not re.search(
            rf"(?i)\b(?:includes? (?:a |full )?{claim.includes}|{claim.includes} included)\b",passage):
        raise ValueError("Full meal inclusion unconfirmed")
    if not claim.price:
        return []
    # Parse the source line independently, including qualifiers outside the quoted substring.
    values = offers(body,row["url"],prefs.zone,category)
    linked = [o for o in values if claim.price.strip(" .") in o["evidence"] or
              o["evidence"].strip(" .") in claim.price]
    if not linked:
        raise ValueError("Price requires a complete supported amount and unit")
    return values if kind in ("heading","title","row","listing") else linked


class DiscoveryTools(FixtureTools):
    dynamic = True

    def __init__(self, adapter, prefs, context, catalog, **kwargs):
        super().__init__(prefs,context,catalog,**kwargs)
        self.adapter = adapter
        self.places = getattr(adapter,"places",self.places)
        self.sources = {}
        self.pages = {}
        self.remaining = adapter.budget.slot.searches
        self.baseline = False
        self.baseline_ids = set()
        self.deadline = time.monotonic()+180
        self.trace = adapter.trace

    def research(self, args):
        matched = self.adapter.budget.slot.condition=="matched"
        key = ("packet",) if matched else (args.query,args.language)
        if key not in self.pages:
            if args.page:
                return outcome("unavailable",issue="start_at_page_zero")
            if matched:
                raw = self.catalog["packet"]
            else:
                baseline = args.purpose=="baseline"
                if self.remaining<=0 or (baseline and self.baseline) or (
                        not baseline and not self.baseline and self.remaining==1):
                    return outcome("denied",issue="search_limit")
                self.remaining -= 1
                self.baseline |= baseline
                self.catalog["baseline_used"] = self.baseline
                raw = self.adapter.research(f"{self.prefs.destination} {args.query}",args.language,
                                            self.deadline-time.monotonic())
            ids = []
            for item in raw:
                source = source_record(item)
                if source:
                    sid = "s"+hashlib.sha256(json.dumps(source,sort_keys=True).encode()).hexdigest()[:20]
                    self.sources[sid] = source
                    if sid not in ids:
                        ids.append(sid)
            if matched:
                self.baseline_ids.update(ids[:self.catalog.get("baseline_count",0)])
            elif args.purpose=="baseline":
                self.baseline_ids.update(ids)
            self.pages[key] = ids
        ids = self.pages[key]
        start = args.page*10
        results = []
        for sid in ids[start:start+10]:
            row = self.sources[sid]
            results.append(dict(source=sid,title=row["title"],url=row["url"],excerpt=row["snippet"][:1600],
                                length=len(row["snippet"]),truncated=len(row["snippet"])>1600))
        self.trace.append(dict(operation="evidence",purpose=args.purpose,page=args.page,sources=[(r["source"],r["length"],r["truncated"]) for r in results]))
        return outcome("ok" if results else "unavailable",sources=results,more=start+10<len(ids),
                       searches_left=self.remaining)

    def venue(self,key):
        if key not in self.known or key not in self.catalog["venues"]:
            raise ValueError("Unknown candidate")
        row = self.catalog["venues"][key]
        if row["destination"]!=self.prefs.destination:
            raise ValueError("Wrong destination")
        return row

    def inspect_venue(self,args):
        req = args.request
        if isinstance(req,Passage):
            row = self.sources.get(req.source)
            if not row or req.offset>=len(row["snippet"]):
                return outcome("unavailable",issue="unknown_span")
            return outcome(source=req.source,offset=req.offset,text=row["snippet"][req.offset:req.offset+4000],
                           more=req.offset+4000<len(row["snippet"]))
        if isinstance(req,Inspection):
            if req.candidate not in self.known:
                return outcome("unavailable",issue="unknown_candidate")
            result = super().inspect_venue(req)
            if "price" in req.fields:
                result["fields"]["offers"] = self.venue(req.candidate)["offers"]
            return result
        try:
            result = self.nominate(req)
        except (ValueError,KeyError) as error:
            result = outcome("conflict",issue=str(error) if isinstance(error,ValueError) else "Unknown source")
        self.trace.append(dict(operation="nomination",sources=[l.source for l in req.listings],
                               status=result["status"],candidate=result.get("candidate"),issue=result.get("issue")))
        return result

    def nominate(self,req):
        first = req.listings[0]
        names = {fold(first.name),*(fold(n) for n in first.aliases)}
        verified = {}
        choices = []
        for claim in req.listings:
            if not names.intersection(fold(n) for n in [claim.name,*claim.aliases]):
                raise ValueError("No shared identity")
            source = self.sources[claim.source]
            choices.extend(listing_claim(source,claim,self.prefs,req.category))
            for field in ("address","meeting","hours","includes"):
                value = getattr(claim,field)
                if value and fold(verified.setdefault(field,value))!=fold(value):
                    raise ValueError("Conflicting "+field)
        if re.search(r"(?i)https?://|@|[<>]",req.reason):
            raise ValueError("Use plain explanation text")
        allowed = topics([*self.prefs.interests,*self.context["preferences"].get("requested_activities",[])])
        if any(x not in allowed for x in req.interests):
            raise ValueError("Unknown traveler preference")
        key = "v"+hashlib.sha256(req.model_dump_json().encode()).hexdigest()[:20]
        labels = list(dict.fromkeys(n for c in req.listings for n in [c.name,*c.aliases] if n!=first.name))
        row = dict(title=first.name,destination=self.prefs.destination,category=req.category,
                   aliases=labels,topics=req.interests,passage=first.evidence,reason=req.reason,
                   url=self.sources[first.source]["url"],offers=choices,
                   includes=[verified.pop("includes")] if "includes" in verified else [],
                   sources=[self.sources[c.source]["url"] for c in req.listings],
                   claims=[c.model_dump() for c in req.listings],**verified)
        price_record(row,self.rates,self.rate_day,self.prefs.currency,usd_per_unit(self.prefs.currency,self.rates))
        row["baseline"] = any(c.source in self.baseline_ids for c in req.listings)
        row["local"] = any(re.search(r"(?i)\b(?:locally owned|independently owned|family.run)\b",c.evidence)
                           for c in req.listings)
        selected = applicable(row)
        if (selected and selected["kind"]!="approximate" and
                not any(o.get("season") or o["unit"] not in ("person","group") for o in choices)):
            row["selected"] = selected
        self.catalog["venues"][key] = row
        self.known.add(key)
        return outcome(candidate=key,title=first.name,offers=choices,price_conflict=row.get("price_conflict",False))

    def quote(self,key):
        item = self.venue(key).get("selected")
        if not item:
            return None
        return self.price_offer({"currency":item["currency"],"low":item["low"],"high":item["high"],
            "basis":"party" if item["unit"]=="group" else "person","from":item["kind"]=="from"})

    def check_geography(self,args):
        result = super().check_geography(args)
        self.trace.append(dict(operation="geography",status=result["status"],day=args.day,
                               matches={k:v["status"] for k,v in result.get("places",{}).items()}))
        return result

    def validate_itinerary(self,proposal):
        result = super().validate_itinerary(proposal)
        self.trace.append(dict(operation="validation",status=result["status"],issue=result.get("issue"),
                               candidates=[v.candidate for v in proposal.visits]))
        if self.projection:
            enrich(self,self.projection)
            result["stops"] = [dict(candidate=a["source_id"],matches=a["matched_requests"],
                                price=a["price_details"],location=a["location"],included=a["replaces"])
                               for a in self.projection["activities"]]
            result["warnings"] = self.projection["note"]
        return result


def enrich(tools,plan):
    from .stop_info import describe
    groups = {}
    p = tools.prefs
    def totals(items):
        party = [sum((pair[i] for _,pair in items),Decimal(0)) for i in (0,1)]
        return dict(count=len(items),listed=len(items),party=[str(display_cents(v)) for v in party],
                    per_person=[str(display_cents(v/p.party_size)) for v in party])
    for a in plan["activities"]:
        data = tools.venue(a["source_id"])
        intro = describe(a,p.destination,{})
        intro["description"] = data["reason"]
        a.update(intro=intro,offers=data["offers"],comparison_sources=data["sources"],
                 price_conflict=data.get("price_conflict",False),evidence_refs=data["claims"],
                 price_quote=data.get("selected",{}).get("evidence"))
        q = a["price_details"]
        if not q or q["high"] is None:
            continue
        unit = p.currency if q["rate"] else q["original"]
        values = [Decimal(q[k])*Decimal(q["rate"] or 1) for k in ("low","high")]
        groups.setdefault(unit,[]).append((a["category"],values))
        a["planning_price"] = dict(kind="listed",currency=unit,source=data["selected"]["source"],
                                   **totals([(a["category"],values)]))
    plan.update(plan["activities"][0])
    plan["planning_ranges"] = {unit:{group:totals([r for r in items if group=="total" or group==r[0]])
        for group in ("total","food","activities")} for unit,items in groups.items()}
    plan["overall_limit"] = str(p.total_budget_per_person) if p.total_budget_per_person is not None else None
