"""Unseeded, source-scoped discovery for the 8.13 rehearsal."""
from decimal import Decimal
import hashlib
import json
import re
import time

from ..adapters.sources import collect_sources
from ..contracts import Inspection, InspectEvidence, Lookup, Passage, Nomination
from ..currency.costs import display_cents, usd_per_unit
from ..currency.offers import applicable, offers, price_record
from .planning_tools import FixtureTools, TOOLS, outcome
from .research import section, topics, supported_heading
from .venue_quality import specific
from .trip_views import public_link
from .venue_record import fold

CAPABILITIES = {**TOOLS,
    "research": (Lookup, "Returns source_ evidence only. Start each search at page 0. In matched mode "
                 "all queries share one packet, so change page to see more."),
    "read_source": (Passage, "Read a source_ passage at an offset. This never creates a venue."),
    "register_venue": (Nomination, "Verify ONE named establishment using source_ IDs and its published name. "
                       "Evidence may be null. Python locates the listing and drops unsupported attributes independently. "
                       "Submit calls in parallel. Use null for unsupported fields. "
                       "Returns a venue_ candidate only after verification."),
    "inspect_venue": (Inspection, "Read a registered venue_ candidate. Use read_source for source_ IDs."),
}
del CAPABILITIES["get_trip_context"]  # The current trip is always in the request.


def bound_schema(contract, known):
    """Constrain only venue references. Source strings can never grant scheduling rights."""
    schema = contract.model_json_schema()
    if known:
        for node in [schema, *schema.get("$defs",{}).values()]:
            for field, spec in node.get("properties",{}).items():
                if field in ("candidate","candidates","offers"):
                    target = spec.get("items",spec)
                    if target.get("type")!="string":
                        continue  # CandidateBatch contains objects, not venue references.
                    target.pop("pattern",None)
                    target["enum"] = sorted(known)
    return schema


def interactive_schema(contract,tools):
    """Specialize the shared contracts with the capabilities of this turn."""
    from datetime import timedelta
    schema = bound_schema(contract,tools.known)
    dates = [str(tools.prefs.start+timedelta(days=i))
             for i in range((tools.prefs.end-tools.prefs.start).days+1)]
    for node in [schema,*schema.get("$defs",{}).values()]:
        props = node.get("properties",{})
        for key,values in (("day",dates),("source",sorted(tools.visible)),("need",sorted(tools.context["needs"]))):
            if key in props and values:
                props[key] = dict(type="string",enum=values)
        if "purpose" in props:
            props["purpose"]["enum"].remove("baseline")
        if "links" in props:
            # Legacy topics are computed from verified links, never submitted as proof.
            props.pop("interests",None)
            if "interests" in node["required"]:
                node["required"].remove("interests")
            if not tools.context["needs"]:
                props["links"]["maxItems"] = 0
    return schema


def schema_tools(tools):
    enabled = {"research"}
    if tools.sources:
        enabled.update(("read_source","register_venue"))
    if tools.known:
        enabled.update(("inspect_venue","calculate_costs","check_geography","validate_itinerary"))
    return [dict(type="function",name=name,strict=True,description=description,
                 parameters=bound_schema(contract,tools.known))
            for name,(contract,description) in CAPABILITIES.items() if name in enabled]


def source_record(raw):
    result = collect_sources([raw])
    if not result or not public_link(result[0]["url"]):
        return None
    row = result[0]
    row["snippet"] = raw["content"].strip()
    return row


def contains(text, value):
    return bool(fold(value) and f" {fold(value)} " in f" {fold(text)} ")


def listing_claim(row, claim, prefs, category, matched, *, agent=False):
    """Resolve the source ourselves. Model excerpts and aliases cannot establish identity."""
    name = claim.name
    body, kind = section(name, row)
    if not body:
        body = next((line for line in row["snippet"].splitlines() if contains(line, name)), "")
        kind = "mention"
        if not body and contains(row["title"], name):
            body, kind = row["title"], "title_only"
    city = prefs.destination.partition(",")[0]
    if agent and kind=="session":
        # section() already binds this provider's published product to its own block.
        # Retain its name for identity without joining sibling descriptions.
        if not contains(row["snippet"], name):
            raise ValueError("Verify this session's published name.")
        body = name+"\n"+body
    if agent and kind=="title":
        # An unheaded page may cover multiple listings. Preserve only a named span.
        span = claim.evidence
        if span and span in body and contains(span,name) and not re.search(r"[;•]|\n[-*]",span):
            # A submitted fragment cannot remove price qualifiers or time constraints.
            lines = [s for s in re.split(r"[;•\n]|(?<=\.)\s+",body) if span.strip(" .") in s]
            if len(lines)==1:
                body = lines[0]
            elif span.strip()!=body.strip():
                kind = "mention"
        else:
            kind = "mention"
    # A matching published listing and independently named passage can establish
    # identity without interpreting the name with the legacy English title rules.
    named = agent and kind in ("title","heading","session","row") and contains(body,name) and (
        contains(row["title"],name) or (claim.address and contains(body,claim.address)))
    if (not body or re.search(r"[|<>]|https?://", name) or (not named and not specific(name, prefs.destination, body, category=="food"))
            or not contains(row["title"]+" "+body, name)
            or (not matched and not contains(row["title"]+" "+row["url"]+" "+body, city))):
        raise ValueError("Need a source identifying this venue in the destination")
    if kind=="heading" and not named and not matched and not supported_heading(name,body,row) and not (
            claim.address and contains(body,claim.address)):
        raise ValueError("Confirm this heading with a named venue listing")
    if kind=="title_only" and fold(name)==fold(row["title"]) and not contains(row["snippet"],name):
        raise ValueError("Find a listing for the establishment within this page")
    if kind=="mention":
        # A directory can mention multiple venues on one line. Keep identity only.
        body = next((s for s in re.split(r"[;•\n]|(?<=\.)\s+",body) if contains(s,name)),name)
    facts = body if kind not in ("mention","title_only") else ""
    updates = {"evidence":body}
    for field in ("address","meeting","hours"):
        value = getattr(claim,field)
        if value and not re.search(r"(?<!\w)"+re.escape(" ".join(value.split()))+r"(?!\w)",
                                   " ".join(facts.split()),re.I):
            updates[field] = None
    updates["aliases"] = [a for a in claim.aliases if contains(facts,a) and
                          (fold(a)==fold(name) or re.search(re.escape(name)+r"\s*\("+re.escape(a)+r"\)",facts,re.I))]
    if claim.includes and not re.search(
            rf"(?i)\b(?:includes? (?:a |full )?{claim.includes}|{claim.includes} included)\b",facts):
        updates["includes"] = None
    values = offers(facts,row["url"],prefs.zone,category) if facts and claim.price else []
    if claim.price and not any(claim.price.strip(" .") in o["evidence"] or
                               o["evidence"].strip(" .") in claim.price for o in values):
        updates["price"] = None
        values = []
    omitted = {k for k,v in updates.items() if k!="evidence" and getattr(claim,k)!=v}
    if agent and values:
        # One overlapping term cannot authorize a different offer.
        values = [o for o in values if o["evidence"].strip(" .") == claim.price.strip(" .")]
        if len(values)!=1:
            values = []
            updates["price"] = None
            omitted.add("price")
    return claim.model_copy(update=updates), values, omitted


class DiscoveryTools(FixtureTools):
    dynamic = True

    def __init__(self, adapter, prefs, context, catalog, **kwargs):
        super().__init__(prefs,context,catalog,**kwargs)
        self.events = []
        self.fresh_sources = set()
        self.adapter = adapter
        self.places = getattr(adapter,"places",self.places)
        self.sources = catalog.setdefault("source_records",{})
        self.visible = catalog.setdefault("visible_sources",set())
        self.search_log = {}
        self.travel_checks = {}
        self.pages = {}
        self.remaining = adapter.budget.slot.searches
        self.baseline = False
        self.baseline_ids = set()
        self.deadline = time.monotonic()+180
        self.trace = adapter.trace
        self.refactor = context.get("policy_version")==2
        self.first_limit = None

    def ensure_baseline(self):
        from ..adapters.model import ModelResponseError
        rows = self.adapter.research(f"top things to do in {self.prefs.destination}","en",
                                     self.deadline-time.monotonic())
        for raw in rows[:10]:
            row = source_record(raw)
            if row:
                sid = "source_"+hashlib.sha256(json.dumps(row,sort_keys=True).encode()).hexdigest()[:20]
                row.update(role="baseline",language="en",retrieved=self.catalog["operation_time"])
                self.sources[sid] = row
                self.baseline_ids.add(sid)
                self.visible.add(sid)
        if not self.baseline_ids:
            raise ModelResponseError("No usable baseline. Retry before planning.")
        self.catalog.update(baseline_used=True,baseline_ids=sorted(self.baseline_ids))
        self.baseline = True

    def register_record(self, raw):
        from pydantic import ValidationError
        from ..contracts import SupportedCandidate
        from .turn_validation import shape
        from copy import deepcopy
        data = deepcopy(raw)
        failures = []
        try:
            candidate = SupportedCandidate.model_validate(data)
        except ValidationError as error:
            failures = shape(error,SupportedCandidate)
            bad_links = set()
            for item in error.errors():
                loc = item["loc"]
                if len(loc)>=3 and loc[0]=="listings" and loc[2] in (
                        "price","address","meeting","evidence","aliases","hours","includes"):
                    data["listings"][loc[1]][loc[2]] = [] if loc[2]=="aliases" else None
                elif len(loc)>=2 and loc[0]=="links" and isinstance(loc[1],int):
                    bad_links.add(loc[1])
                else:
                    return outcome("conflict",issue="Correct the candidate fields",validation=failures)
            if bad_links:
                data["links"] = [l for i,l in enumerate(data["links"]) if i not in bad_links]
            candidate = SupportedCandidate.model_validate(data)
        if any(c.source not in self.visible for c in candidate.listings):
            return outcome("conflict",issue="Choose a visible source ID from the search results")
        result = self.register_venue(candidate)
        if result.get("eligible"):
            from .quality import supported_links
            links = supported_links(self,self.venue(result["candidate"]))
            result["verified_needs"] = sorted(links)
            result["unsupported_links"] = [i for i,l in enumerate(candidate.links) if l.need not in links]
        if failures:
            result["validation"] = failures
            result.setdefault("omitted",[]).extend(e["field"] for e in failures)
        return result

    def submit_candidates(self,args):
        raw = args if isinstance(args,dict) else args.model_dump() if hasattr(args,"model_dump") else {}
        batch = raw.get("candidates")
        if set(raw)!={"candidates"} or not isinstance(batch,list) or not 1<=len(batch)<=5:
            raise ValueError("Submit one to five candidates.")
        items = []
        for candidate in batch:
            try:
                items.append(self.register_record(candidate))
            except ValueError:
                items.append(outcome("conflict",issue="Check this candidate's fields"))
        return outcome(items=items)

    def capabilities(self):
        from ..contracts import CandidateBatch, SupportedCandidate
        spec = dict(CAPABILITIES)
        spec["research"] = (Lookup,"Search public sources. Baseline already cached. Page 0 starts a search. No private data.")
        spec["calculate_costs"] = (spec["calculate_costs"][0],"Pass distinct venue IDs in offers to compare verified costs. Unknown is not zero.")
        spec["register_venue"] = (SupportedCandidate,"Submit one named establishment with its source ID. Use a named evidence span. Link each supported need ID to an exact feature phrase. Use null for unknowns.")
        spec["submit_candidates"] = (CandidateBatch,"Register up to five independent candidates with feature links. Each returns its own venue ID or issue.")
        return spec

    def research(self, args):
        matched = self.adapter.budget.slot.condition=="matched"
        key = ("packet",) if matched else (args.query,args.language)
        if self.refactor and args.purpose=="baseline":
            return outcome("denied",issue="Use existing baseline IDs",ids=sorted(self.baseline_ids))
        if self.refactor:
            cache = self.catalog.setdefault("queries_used",{})
            cache_key = hashlib.sha256(json.dumps([args.query.strip().casefold(),args.language]).encode()).hexdigest()
            if cache_key in cache:
                self.pages[key] = cache[cache_key]
        if key not in self.pages:
            if args.page:
                return outcome("unavailable",issue="start_at_page_zero")
            if matched:
                raw = self.catalog["packet"]
            else:
                baseline = args.purpose=="baseline"
                if self.remaining<=0 or (baseline and self.baseline) or (
                        not baseline and not self.baseline and self.remaining==1):
                    self.first_limit = self.first_limit or "search_limit"
                    return outcome("denied",issue="search_limit")
                if self.refactor:
                    self.reserve()
                self.remaining -= 1
                self.baseline |= baseline
                self.catalog["baseline_used"] = self.baseline
                raw = self.adapter.research(f"{self.prefs.destination} {args.query}",args.language,
                                            self.deadline-time.monotonic())
            ids = []
            for item in raw:
                source = source_record(item)
                if source:
                    sid = "source_"+hashlib.sha256(json.dumps(source,sort_keys=True).encode()).hexdigest()[:20]
                    if self.refactor:
                        source.update(role=args.purpose,language=args.language,retrieved=self.catalog["operation_time"])
                    self.sources.setdefault(sid,source)
                    if sid not in ids:
                        ids.append(sid)
            if matched:
                self.baseline_ids.update(ids[:self.catalog.get("baseline_count",0)])
            elif args.purpose=="baseline":
                self.baseline_ids.update(ids)
            self.pages[key] = ids
            if self.refactor:
                cache[cache_key] = ids
        ids = self.pages[key]
        start = args.page*10
        results = []
        for sid in ids[start:start+10]:
            self.visible.add(sid)
            row = self.sources[sid]
            results.append(dict(source=sid,title=row["title"],url=row["url"],excerpt=row["snippet"][:1600],
                                length=len(row["snippet"]),truncated=len(row["snippet"])>1600))
        self.fresh_sources.update(r["source"] for r in results)
        self.search_log[(key,args.page)] = dict(query=key[0],page=args.page,more=start+10<len(ids))
        self.trace.append(dict(operation="evidence",purpose=args.purpose,page=args.page,sources=[(r["source"],r["length"],r["truncated"]) for r in results]))
        return outcome("ok" if results else "unavailable",sources=results,
                       next_action="Use register_venue with a named source before scheduling.",more=start+10<len(ids),
                       searches_left=self.remaining)

    def venue(self,key):
        if key not in self.known or key not in self.catalog["venues"]:
            raise ValueError("Unknown candidate")
        row = self.catalog["venues"][key]
        if row["destination"]!=self.prefs.destination:
            raise ValueError("Wrong destination")
        return row

    def research_gaps(self):
        """Identify missing choices without prescribing a venue, query or time."""
        from .venue_record import same
        message = self.context.get("message")
        if message:
            if isinstance(message,dict) and message.get("action")=="add":
                prior = {v["candidate"] for v in self.context["schedule"]["visits"]}
                if not any(key not in prior and any(c["source"] in self.fresh_sources
                           for c in self.venue(key)["claims"]) for key in self.known):
                    return ["Research and register the newly requested stop"]
            return []
        distinct = []
        for key in sorted(self.known):
            row = self.venue(key)
            if not any(same(row,other) for other in distinct):
                distinct.append(row)
        days = (self.prefs.end-self.prefs.start).days+1
        activities = sum(row["category"]=="activities" for row in distinct)
        meals = len(distinct)-activities
        gaps = []
        if activities<days:
            gaps.append(f"Only {activities} distinct activities for {days} days. Find more.")
        if meals<days:
            gaps.append(f"Only {meals} restaurants for {days} days. Find distinct dining options.")
        for activity in self.context["preferences"].get("requested_activities",[]):
            if not any(activity in row["topics"] for row in distinct):
                gaps.append("Find evidence for "+activity)
        return gaps

    def working_state(self, draft):
        return dict(eligible=self.registry(), draft=draft, searches_left=self.remaining,
                    pages=list(self.search_log.values()), places=self.points,
                    travel_checks=list(self.travel_checks.values()),
                    sources={k:v["title"] for k,v in self.sources.items() if k in self.visible})

    def registry(self):
        entries = {}
        for key in sorted(self.known):
            row = self.venue(key)
            fields = ("title","category","topics","hours","address","meeting","includes","reason")
            entries[key] = {field:row[field] for field in fields if field in row}
            if self.refactor:
                from .quality import supported_links
                links = supported_links(self,row)
                entries[key]["links"] = links
                entries[key]["topics"] = [self.context["needs"][k]["value"] for k in links]
                if set(entries[key]["topics"]) != set(row["topics"]):
                    entries[key].pop("reason",None)
            if row.get("session"):
                entries[key]["session"] = row["session"]
            entries[key]["price"] = self.quote(key)
            entries[key]["sources"] = [claim["source"] for claim in row["claims"]]
        return entries

    def reference_error(self, ids):
        invalid = sorted(set(ids)-self.known)
        if invalid:
            return outcome("conflict", issue="unregistered_venue", invalid=invalid,
                           eligible=self.registry(),
                           action="Use a listed venue_ ID. For new venues call register_venue with "
                                  "source_ evidence. Reading a source does not register a venue.")

    def read_source(self,args):
        if self.refactor and args.source not in self.visible:
            return outcome("conflict",issue="Choose a visible source ID")
        return self.inspect_venue(InspectEvidence(request=args))

    def register_venue(self,args):
        return self.inspect_venue(InspectEvidence(request=args))

    def inspect_venue(self,args):
        req = args if isinstance(args,Inspection) else args.request
        if isinstance(req,Passage):
            row = self.sources.get(req.source)
            if not row or req.offset>=len(row["snippet"]):
                return outcome("unavailable",issue="unknown_span")
            return outcome(source=req.source,offset=req.offset,text=row["snippet"][req.offset:req.offset+4000],
                           more=req.offset+4000<len(row["snippet"]))
        if isinstance(req,Inspection):
            if req.candidate not in self.known:
                return self.reference_error([req.candidate])
            result = super().inspect_venue(req)
            result["candidate"] = result.pop("source")
            if "price" in req.fields:
                result["fields"]["offers"] = self.venue(req.candidate)["offers"]
            return result
        try:
            result = self.nominate(req)
        except (ValueError,KeyError) as error:
            result = outcome("conflict",issue=str(error) if isinstance(error,ValueError) else "Unknown source")
            result["action"] = ("Submit one establishment per register_venue call. Use read_source "
                                "to check the name and destination and leave unsupported optional fields null.")
        self.trace.append(dict(operation="nomination",sources=[l.source for l in req.listings],
                               status=result["status"],candidate=result.get("candidate"),issue=result.get("issue")))
        return result

    def nominate(self,req):
        first = req.listings[0]
        names = {fold(first.name),*(fold(n) for n in first.aliases)}
        if any(not names.intersection(fold(n) for n in [c.name,*c.aliases]) for c in req.listings):
            raise ValueError("Different establishments require separate parallel register_venue calls")
        bound, choices, omitted, verified = [], [], set(), {}
        for original in req.listings:
            try:
                claim, prices, dropped = listing_claim(self.sources[original.source], original,
                    self.prefs, req.category, self.adapter.budget.slot.condition=="matched",agent=self.refactor)
            except (KeyError,ValueError):
                if not self.refactor:
                    raise
                omitted.add(original.source)
                continue
            bound.append(claim)
            choices.extend(prices)
            omitted.update(dropped)
        if not bound:
            raise ValueError("Need a source identifying this venue in the destination")
        prior = None
        if self.refactor:
            names = {fold(bound[0].name),*(fold(x) for x in bound[0].aliases)}
            for candidate in sorted(self.known):
                old = self.venue(candidate)
                if old["category"] != req.category or not names.intersection(
                        fold(x) for x in [old["title"],*old["aliases"]]):
                    continue
                address = bound[0].address
                if address and old.get("address") and fold(address)!=fold(old["address"]):
                    continue
                if not (address and old.get("address")) and not any(
                        self.sources[c.source]["url"] in old["sources"] for c in bound):
                    raise ValueError("Ambiguous branch. Supply shared source or matching address.")
                from ..contracts import Listing
                prior = candidate
                bound = [Listing.model_validate(c) for c in old["claims"]]+bound
                choices = old["offers"]+[o for o in choices if o not in old["offers"]]
                break
        first = bound[0]
        names = {fold(first.name), *(fold(n) for n in first.aliases)}
        for claim in bound:
            if not names.intersection(fold(n) for n in [claim.name,*claim.aliases]):
                raise ValueError("Different establishments require separate parallel register_venue calls")
            for field in ("address","meeting","hours","includes"):
                value = getattr(claim,field)
                if value and fold(verified.setdefault(field,value))!=fold(value):
                    if field=="address":
                        raise ValueError("Conflicting addresses. Verify the branch")
                    omitted.add(field)
                    verified[field] = ""
        verified = {k:v for k,v in verified.items() if v}
        allowed = [] if self.refactor else topics([*self.prefs.interests,*self.context["preferences"].get("requested_activities",[])])
        interests = [x for x in allowed if any(fold(x)==fold(t) for t in req.interests)]
        if any((fold(first.name)==fold(x) if self.refactor else contains(first.name,x))
               for x in (*self.prefs.avoid,*self.prefs.rejected)):
            raise ValueError("Choose a venue outside the traveler exclusions")
        reason = "Suggested stop for " + ", ".join(interests) + "." if interests else "Suggested stop. Check details with the source."
        if self.refactor:
            reason = req.reason
            interests = [n["value"] for k,n in self.context["needs"].items()
                         if any(link.need==k for link in req.links)]
        req = req.model_copy(update={"listings":bound,"interests":interests,"reason":reason})
        key = "venue_"+hashlib.sha256(req.model_dump_json().encode()).hexdigest()[:20]
        if self.refactor:
            identity = [self.prefs.destination,req.category,fold(first.name),fold(verified.get("address",""))]
            key = prior or "venue_"+hashlib.sha256(json.dumps(identity).encode()).hexdigest()[:20]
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
        if self.refactor:
            row["links"] = [l.model_dump() for l in req.links]
            if prior:
                row["links"].extend(l for l in old.get("links",[]) if l not in row["links"])
            row["baseline"] |= any(self.sources[s]["url"] in row["sources"] or
                any(contains(self.sources[s]["title"]+" "+self.sources[s]["snippet"],name)
                    for name in [row["title"],*labels]) for s in self.baseline_ids)
            row["local"] = row["local"] and not row["baseline"]
            row["branch_id"] = key
            row["experience_id"] = "experience_"+key.removeprefix("venue_")
            row["provenance"] = []
            for c in bound:
                source = self.sources[c.source]
                body,kind = section(c.name,source)
                if kind=="session":
                    provider = source["title"].rsplit(" | ",1)[-1]
                    identity = [self.prefs.destination,fold(provider),fold(verified.get("address",""))]
                    row["branch_id"] = "branch_"+hashlib.sha256(json.dumps(identity).encode()).hexdigest()[:20]
                    from .research import session_terms
                    terms = session_terms(body)
                    if not terms or (row.get("session") and row["session"]!=terms):
                        raise ValueError("Confirm a consistent published duration and start for this session.")
                    row["session"] = terms
                    row["minutes"] = terms["minutes"]
                    row["hours"] = body
                offset = source["snippet"].find(body if kind=="session" else c.evidence)
                row["provenance"].append(dict(source=c.source, offset=offset if offset>=0 else None,
                    length=len(body if kind=="session" else c.evidence), retrieved=source.get("retrieved"), role=source.get("role"),
                    language=source.get("language")))
            row["retrieved"] = old["retrieved"] if prior else self.catalog["operation_time"]
        selected = applicable(row)
        if (selected and selected["kind"]!="approximate" and
                not any(o.get("season") or o["unit"] not in ("person","group") for o in choices)):
            row["selected"] = selected
        self.catalog["venues"][key] = row
        self.known.add(key)
        return outcome(candidate=key,eligible=True,omitted=sorted(omitted),title=first.name,offers=choices,price_conflict=row.get("price_conflict",False))

    def quote(self,key):
        item = self.venue(key).get("selected")
        if not item:
            return None
        return self.price_offer({"currency":item["currency"],"low":item["low"],"high":item["high"],
            "basis":"party" if item["unit"]=="group" else "person","from":item["kind"]=="from"})

    def check_geography(self,args):
        if self.refactor and not self.context.get("geography_consent"):
            return outcome("denied",issue="Geography consent required")
        result = super().check_geography(args)
        if result.get("legs"):
            self.travel_checks[(args.day,args.mode,tuple(args.candidates))] = dict(
                day=args.day,mode=args.mode,candidates=args.candidates,legs=result["legs"])
        self.trace.append(dict(operation="geography",status=result["status"],day=args.day,
                               matches={k:v["status"] for k,v in result.get("places",{}).items()}))
        return result

    def validate_itinerary(self,proposal):
        result = self.reference_error(v.candidate for v in proposal.visits)
        message = self.context.get("message")
        if not result and isinstance(message,dict) and message.get("action")=="add":
            prior = {v["candidate"] for v in self.context["schedule"]["visits"]}
            if not any(v.candidate not in prior and any(c["source"] in self.fresh_sources
                       for c in self.venue(v.candidate)["claims"]) for v in proposal.visits):
                result = outcome("conflict",issue="Research the addition and register a new venue from those results")
        if result:
            self.projection = None
        else:
            result = super().validate_itinerary(proposal)
        if "duplicates a venue" in result.get("issue",""):
            result["action"] = ("Use each venue just once across the whole trip. Research other distinct venues "
                                "if necessary. Leave a gap rather than repeating any stop.")
        self.trace.append(dict(operation="validation",status=result["status"],issue=result.get("issue"),
                               candidates=[v.candidate for v in proposal.visits]))
        if self.projection:
            from ..adapters.live_trial import LiveTrial
            if isinstance(self.adapter,LiveTrial):
                self.projection["note"] = self.projection["note"].removeprefix("Synthetic evaluation. ")
            enrich(self,self.projection)
            if self.refactor:
                from .quality import assess
                assess(self,self.projection)
                result["assessment"] = self.projection["assessment"]
                result["advisory_fit"] = {a["source_id"]:a["fit"] for a in self.projection["activities"]}
                result["unmatched"] = self.projection["unmatched_requests"]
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
