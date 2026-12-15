import hashlib
import json
import pytest
from scripts.compare_inference import compare, CASES, Empty


def test_matched_replay(tmp_path):
    record = dict(title="Gallery Rose",snippet="Gallery Rose. Open daily 10:00-19:00. Free admission.",
                  url="https://example.org/gallery")
    data = dict(baseline=[record],evidence={"source-1":record},
                live_preview={"retrieved_at":"2026-12-15T19:00:00+00:00"})
    raw = json.dumps(data).encode()
    case = dict(CASES[1],hash=hashlib.sha256(raw).hexdigest())
    class Fake(Empty):
        def generate(self,*args,schema_name,**kw):
            if schema_name=="live_venues":
                return {"venues":[dict(source_id="source-1",venue="Gallery Rose")]}
            return super().generate(*args,schema_name=schema_name,**kw)
    from scripts.compare_inference import dry_pair, simulation
    dry = dry_pair(case,raw,simulation(tmp_path),"a"*32)
    assert dry["matched"] and dry["receipts"] == dry["second"]["calls"] > 0
    assert dry["held"] == 0 and dry["simulated_nano_usd"] == dry["receipts"]*120000
    pair = compare(case,raw,Fake(),Fake())
    assert pair["matched"] and pair["first"]["reopened"],pair
    with pytest.raises(ValueError):
        compare(case,raw+b" ",Fake(),Fake())
    data["evidence"] = {}
    raw = json.dumps(data).encode()
    case["hash"] = hashlib.sha256(raw).hexdigest()
    assert compare(case,raw,Fake(),Fake())["first"]["failure"]=="baseline_only"
