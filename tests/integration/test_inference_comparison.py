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


def test_isolated_snapshot_refresh(monkeypatch,tmp_path):
    import scripts.live_comparison as live
    class Search:
        calls = 0
        def search(self,query,**kwargs):
            self.calls += 1
            return [dict(title="Example Gallery",content="Art. contact me@example.com",
                         url=f"https://example.org/{self.calls}?token=private")]
    monkeypatch.setattr(live,"PRIVATE",tmp_path)
    monkeypatch.setattr(live,"TavilySearch",Search)
    data = json.dumps({"baseline":[],"evidence":{}}).encode()
    (tmp_path/"sample.json").write_bytes(data)
    case = dict(CASES[-1],city="sample",hash=hashlib.sha256(data).hexdigest())
    amended,raw=live.freeze(case)
    assert b"@example" not in raw and b"private" not in raw
    assert len(json.loads(raw)["evidence"])==2
    assert amended["hash"]==hashlib.sha256(raw).hexdigest()
    with pytest.raises(ValueError):
        live.freeze(dict(case,hash="different"))


def test_command_cannot_run_in_tests():
    from scripts.live_comparison import run
    with pytest.raises(SystemExit):
        run()


def test_recovery_trace_offline_only(tmp_path, monkeypatch):
    from scripts import trace_comparison as diagnostic
    from scripts.compare_inference import Trace
    row = dict(title="Gallery Rose", snippet="Gallery Rose. Open daily 10:00-19:00. Free admission.",
               url="https://example.org/gallery")
    raw = json.dumps(dict(baseline=[row], evidence={"source-1":row},
                          live_preview={"retrieved_at":"2026-12-15T19:00:00+00:00"})).encode()
    case = dict(CASES[1], hash=hashlib.sha256(raw).hexdigest())
    monkeypatch.setattr(diagnostic, "PRIVATE", tmp_path)
    path = tmp_path / "mendoza.json"
    path.write_bytes(raw)
    assert diagnostic.snapshot(case) == (case, raw)
    path.write_bytes(raw + b" ")
    with pytest.raises(ValueError):
        diagnostic.snapshot(case)
    with pytest.raises(SystemExit):
        diagnostic.main()
    before = diagnostic.coordinator.candidates_from, diagnostic.venue_quality.verify
    log = tmp_path / "trace"
    class Gallery(Empty):
        def generate(self, *args, schema_name, **kwargs):
            if schema_name == "live_venues":
                return {"venues":[dict(source_id="source-1", venue="Gallery Rose")]}
            return super().generate(*args, schema_name=schema_name, **kwargs)
    diagnostic.preview(case, raw, Trace(Gallery()), log)
    assert before == (diagnostic.coordinator.candidates_from, diagnostic.venue_quality.verify)
    events = list(map(json.loads, log.read_text().splitlines()))
    assert events[-1]["stats"]["tavily_attempts"] == 0
    assert events[-1]["stops"][0]["title"] == "Gallery Rose"
    assert events[-2]["event"] == "wall"
    assert events[-2]["seconds"] >= sum(e["seconds"] for e in events if e["event"]=="model")


def test_trace_preserves_failure_without_exception_contents(tmp_path):
    from scripts.trace_comparison import measured
    def failed():
        raise RuntimeError("private diagnostic")
    path = tmp_path / "trace"
    with pytest.raises(RuntimeError):
        measured(failed, "model", path)()
    event = json.loads(path.read_text())
    assert event["error"] == "RuntimeError"
    assert "private diagnostic" not in path.read_text()
