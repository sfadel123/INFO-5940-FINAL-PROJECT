import httpx
import json
import pytest
from travel_planner.adapters.openai_responses import prepare, dispatch, HOSTED_MODEL, ModelResponseError

MESSAGES = [{"role":"system","content":"Review"},{"role":"user","content":"Synthetic"}]
SCHEMA = {"type":"object","properties":{}}


@pytest.mark.parametrize("status",["ok","rate_limit","timeout","refused","invalid_schema","unknown_usage","incomplete"])
def test_sdk(status):
    calls = []
    def handle(req):
        calls.append(req)
        if status == "timeout":
            raise httpx.ReadTimeout("private")
        if status == "rate_limit":
            return httpx.Response(429,json={"error":{"message":"private"}})
        part = {"type":"output_text","text":'{"bad":1}' if status=="invalid_schema" else "{}"}
        if status=="refused":
            part = {"type":"refusal","refusal":"private"}
        return httpx.Response(200,json=dict(model=HOSTED_MODEL,
            status="incomplete" if status=="incomplete" else "completed",
            usage=None if status=="unknown_usage" else dict(input_tokens=10,output_tokens=4,
                total_tokens=14,input_tokens_details={"cached_tokens":2}),
            output=[dict(type="message",content=[part])]))
    request = prepare(MESSAGES,schema_name="day_review",schema=SCHEMA)
    result = dispatch(request,25,httpx.MockTransport(handle))
    assert len(calls)==1 and str(calls[0].url)=="https://api.openai.com/v1/responses"
    body = json.loads(calls[0].content)
    assert body == json.loads(request.body) and body["max_output_tokens"]==400
    assert result.status==status and "private" not in repr(result)
    assert bool(result.usage) == (status not in ("unknown_usage","timeout","rate_limit"))


def test_denial():
    for text in ("a@b.example","x"*16000):
        with pytest.raises(ModelResponseError):
            prepare([MESSAGES[0],dict(role="user",content=text)],schema_name="live_venues",schema=SCHEMA)
    with pytest.raises(ModelResponseError):
        dispatch(None,60,None)


def test_unsafe_debug_logging(caplog):
    import logging
    request = prepare(MESSAGES,schema_name="day_review",schema=SCHEMA)
    with caplog.at_level(logging.DEBUG,logger="openai"):
        with pytest.raises(ModelResponseError):
            dispatch(request,25,httpx.MockTransport(lambda _: None))
    assert "Synthetic" not in caplog.text


@pytest.mark.parametrize("code,reason,expected",[
    (401,"invalid_api_key","invalid_key"),(403,"forbidden","access_denied"),
    (429,"insufficient_quota","insufficient_quota"),(500,"error","provider_error")])
def test_status_redaction(code,reason,expected):
    request = prepare(MESSAGES,schema_name="day_review",schema=SCHEMA)
    def handler(req):
        return httpx.Response(code,json={"error":{"code":reason,"message":"private"}})
    result = dispatch(request,25,httpx.MockTransport(handler))
    assert result.status==expected and "private" not in repr(result)


def test_live_blocked_during_pytest():
    from travel_planner.adapters.openai_responses import LiveAttempt
    request = prepare(MESSAGES,schema_name="day_review",schema=SCHEMA)
    permit = LiveAttempt(request.digest,10**11)
    with pytest.raises(ModelResponseError):
        permit.consume(request)
    assert permit.digest is None
