"""Transport is isolated here. Real Gmail delivery is a separate gate."""
from fastapi.testclient import TestClient
from travel_planner.main import create_demo
from travel_planner.identity import mail, accounts

headers = {"origin": "http://testserver", "x-trotters": "1"}
address = {"email": "traveler@example.test"}
login = {**address, "password": "a-test-only-passphrase"}
profile = dict(name="Test", birthday="2000-01-01", interests=["Art"], dietary="None",
               accessibility="Prefer not to share", pace="relaxed")


def test_account_lifecycle(tmp_path, monkeypatch):
    path = tmp_path / "db"
    out = []
    monkeypatch.setattr(mail, "configured", lambda: True)
    monkeypatch.setattr(mail, "deliver", lambda _, code: out.append(code))
    base = "/sample/account"
    with TestClient(create_demo(path), headers=headers) as client:
        assert client.post(base+"/code", json=address, headers={"origin":"https://example.com"}).status_code == 403
        assert client.post(base+"/code", json=address).is_success
        assert client.post(base+"/code", json=address).status_code == 429
        signup = dict(**login, code=out[0], profile=profile)
        assert client.post(base+"/register", json=signup).is_success
        assert client.post(base+"/register", json=signup).status_code == 400
        assert client.get("/sample/saved").json() == []
        update = dict(profile={**profile, "name":"Edited"}, version=1)
        assert client.post(base+"/profile", json=update).is_success
        assert client.post(base+"/profile", json=update).status_code == 409
        cookie = client.cookies.get(accounts.COOKIE)
        assert client.post(base+"/logout", json={}).is_success
        client.cookies.set(accounts.COOKIE, cookie)
        assert client.get("/sample/saved").status_code == 401
    assert login["password"].encode() not in path.read_bytes()
    with TestClient(create_demo(path), headers=headers) as client:
        assert client.get(base).json()["account"] is None
        assert client.post(base+"/login", json=login).json()["profile"]["name"] == "Edited"
        assert client.post(base+"/delete", json=dict(password=login["password"],confirm="DELETE")).is_success
        assert client.post(base+"/login", json=login).status_code == 401


def test_code_limits_and_unconfigured_mail(tmp_path, monkeypatch):
    now = [10000]
    monkeypatch.setattr(accounts, "time", lambda: now[0])
    out = []
    monkeypatch.setattr(mail, "configured", lambda: False)
    base = "/sample/account"
    with TestClient(create_demo(tmp_path / "db"), headers=headers) as client:
        assert client.post(base+"/code", json=address).status_code == 503
        monkeypatch.setattr(mail, "configured", lambda: True)
        monkeypatch.setattr(mail, "deliver", lambda _, code: out.append(code))
        client.post(base+"/code", json=address)
        signup = dict(**login, code=out[0], profile=profile)
        for _ in range(5):
            assert client.post(base+"/register",json={**signup,"code":"abcdef"}).status_code == 400
        assert client.post(base+"/register",json=signup).status_code == 400
        now[0] += 61
        client.post(base+"/code",json=address)
        now[0] += 600
        assert client.post(base+"/register",json={**signup,"code":out[-1]}).status_code == 400


def test_owner_scope_and_trip_specific_preferences(tmp_path, monkeypatch):
    from datetime import date, timedelta

    class Model:
        def generate(self, messages, **kwargs):
            assert address["email"] not in str(messages)
            assert profile["birthday"] not in str(messages)
            return {}

    codes = []
    monkeypatch.setattr(mail, "configured", lambda: True)
    monkeypatch.setattr(mail, "deliver", lambda _, code: codes.append(code))
    base = "/sample/account"
    with TestClient(create_demo(tmp_path / "db", model=Model()), headers=headers) as client:
        client.get("/sample/session")
        day = (date.today()+timedelta(days=30)).isoformat()
        payload = dict(destination="Paris",zone="Europe/Paris",start=day,end=day,party_size=2,
                       interests=["art"],lodging_booked=True,budgets=dict(activities="100",food="100",lodging="100"))
        guest = client.post("/sample/trips",json=payload).json()["trip_id"]
        accept = dict(request_id="save",expected_version=0)
        assert client.post("/sample/trips/"+guest+"/accept",json=accept).is_success
        client.post(base+"/code",json=address)
        defaults = {**profile,"budget_style":"high","dietary":"Vegetarian"}
        assert client.post(base+"/register",json=dict(**login,code=codes[-1],profile=defaults)).is_success
        assert client.get("/sample/saved").json() == []
        own = client.post("/sample/trips",json=payload).json()["trip_id"]
        assert client.post("/sample/trips/"+own+"/accept",json=accept).is_success
        assert client.get("/sample/saved").json()[0]["party_size"] == 2
        turn = client.post("/sample/interview",json={"message":"A budget-conscious solo trip to Rome for three days beginning May 5, 2028."}).json()
        assert turn["facts"]["budget_style"] == "budget-conscious"
        assert turn["facts"]["dietary"] == ["Vegetarian"]
        assert turn["facts"]["pace"] == "relaxed"
        assert client.get(base).json()["account"]["profile"]["budget_style"] == "high"
        client.post(base+"/logout",json={})
        assert [r["trip_id"] for r in client.get("/sample/saved").json()] == [guest]
        assert client.get("/sample/trips/"+own+"/export/ics?version=1").status_code == 404
