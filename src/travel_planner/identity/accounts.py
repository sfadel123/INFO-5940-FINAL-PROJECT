"""Verified local accounts, separate from the existing guest session."""
from contextlib import closing
from datetime import date
from hashlib import sha256
import json
import re
from secrets import randbelow, token_urlsafe
from threading import BoundedSemaphore
from time import time
from typing import Annotated, Literal

from argon2 import PasswordHasher
from argon2.exceptions import VerificationError
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, ConfigDict, Field, SecretStr, StringConstraints, field_validator

from ..contracts import SpendingStyle
from . import mail

COOKIE = "trotters_auth"
hasher = PasswordHasher()
capacity = BoundedSemaphore(2)
Label = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]


class Form(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Address(Form):
    email: str = Field(max_length=254)

    @field_validator("email")
    @classmethod
    def normalize(cls, value):
        value = value.strip().lower()
        if not re.fullmatch(r"[a-z0-9_+.%'-]+@[a-z0-9-]+(?:[.][a-z0-9-]+)+", value):
            raise ValueError("Invalid address")
        return value


class Profile(Form):
    name: Label
    birthday: date
    interests: list[Label] = Field(min_length=1, max_length=5)
    dietary: Label = Field(min_length=2)
    accessibility: Label = Field(min_length=2)
    budget_style: SpendingStyle | None = None
    currency: str = Field(default="USD", pattern="^[A-Z]{3}$")
    pace: Literal["slow", "relaxed", "full days"] | None = None
    airport: str = Field(default="", max_length=80)
    accommodation: str = Field(default="", max_length=100)

    @field_validator("birthday")
    @classmethod
    def past(cls, value):
        if value >= date.today():
            raise ValueError("Birthday must be in the past")
        return value


class Login(Address):
    password: SecretStr = Field(min_length=12, max_length=256)
    remember: bool = False


class Signup(Login):
    code: SecretStr = Field(min_length=6, max_length=6)
    profile: Profile


class Update(Form):
    version: int = Field(ge=1)
    profile: Profile


class Removal(Form):
    password: SecretStr = Field(max_length=256)
    confirm: Literal["DELETE"]


def digest(token):
    return sha256(token.encode()).hexdigest()


def matches(encoded, value):
    try:
        return hasher.verify(encoded, value)
    except VerificationError:
        return False


def account(repo, request):
    token = request.cookies.get(COOKIE)
    if not token:
        return None
    with closing(repo._connect()) as db:
        return db.execute(
            "SELECT a.* FROM accounts a JOIN credentials c USING(owner) WHERE c.digest=? AND c.expires>?",
            (digest(token), int(time())),
        ).fetchone()


def require(repo, request):
    row = account(repo, request)
    if row is None:
        raise HTTPException(401, "Sign in again to access this account.")
    return row


def public(row):
    return dict(email=row["email"], profile=json.loads(row["profile"]), version=row["version"])


def guard(request: Request, response: Response):
    response.headers["Cache-Control"] = "no-store"
    if request.method != "GET" and (request.headers.get("origin") != str(request.base_url).rstrip("/")
                                    or request.headers.get("x-trotters") != "1"):
        raise HTTPException(403, "Open the planner on this site.")
    if not capacity.acquire(blocking=False):
        raise HTTPException(429, "Try again shortly.")
    try:
        yield
    finally:
        capacity.release()


def account_routes(repo, clear_draft):
    router = APIRouter(prefix="/account", dependencies=[Depends(guard)])

    def issue(db, row, remember, request, response):
        token = token_urlsafe(32)
        lifetime = 604800 if remember else 28800
        db.execute("DELETE FROM credentials WHERE expires<=? OR digest=?",
                   (int(time()), digest(request.cookies.get(COOKIE, ""))))
        db.execute("INSERT INTO credentials VALUES(?,?,?)", (digest(token), row["owner"], int(time())+lifetime))
        response.set_cookie(COOKIE, token, max_age=lifetime if remember else None, path="/sample",
                            httponly=True, samesite="strict", secure=request.url.scheme == "https")
        return public(row)

    @router.get("")
    def read(request: Request, response: Response):
        row = account(repo, request)
        if not row and request.cookies.get(COOKIE):
            response.delete_cookie(COOKIE, path="/sample")
        return dict(account=public(row) if row else None, delivery=mail.configured())

    @router.post("/code")
    def send(form: Address):
        if not mail.configured():
            raise HTTPException(503, "Email verification is unavailable. No code was sent.")
        now = int(time())
        code = f"{randbelow(1000000):06d}"
        with closing(repo._connect()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            db.execute("DELETE FROM verification WHERE issued<=?", (now-3600,))
            old = db.execute("SELECT * FROM verification WHERE email=?", (form.email,)).fetchone()
            sends = [t for t in json.loads(old["sends"]) if t > now-3600] if old else []
            if len(sends) >= 5 or (sends and now-sends[-1] < 60):
                raise HTTPException(429, "Please wait before requesting another code.")
            registered = db.execute("SELECT 1 FROM accounts WHERE email=?", (form.email,)).fetchone()
            encoded = hasher.hash(code)
            db.execute("INSERT OR REPLACE INTO verification VALUES(?,?,?,?,?)",
                       (form.email, encoded, now, 0, json.dumps([*sends, now])))
        if not registered:
            try:
                mail.deliver(form.email, code)
            except (OSError, ValueError):
                with closing(repo._connect()) as db, db:
                    db.execute("UPDATE verification SET code_hash=NULL WHERE email=? AND code_hash=?",
                               (form.email, encoded))
                raise HTTPException(503, "Email delivery failed. Request a new code later.") from None
        return {"message": "If eligible, check your inbox. Codes expire in ten minutes."}

    @router.post("/register")
    def register(form: Signup, request: Request, response: Response):
        with closing(repo._connect()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT * FROM verification WHERE email=?", (form.email,)).fetchone()
            if row and row["code_hash"] and row["issued"] > time()-600 and row["guesses"] < 5:
                db.execute("UPDATE verification SET guesses=guesses+1 WHERE email=?", (form.email,))
                if matches(row["code_hash"], form.code.get_secret_value()):
                    owner = token_urlsafe(24)
                    db.execute("UPDATE verification SET code_hash=NULL WHERE email=?", (form.email,))
                    created = db.execute("INSERT OR IGNORE INTO accounts VALUES(?,?,?,?,1)",
                                         (owner, form.email, hasher.hash(form.password.get_secret_value()),
                                          form.profile.model_dump_json()))
                    if created.rowcount:
                        return issue(db, db.execute("SELECT * FROM accounts WHERE owner=?", (owner,)).fetchone(),
                                     form.remember, request, response)
        raise HTTPException(400, "Code invalid or expired. Request another code or sign in.")

    @router.post("/login")
    def login(form: Login, request: Request, response: Response):
        with closing(repo._connect()) as db, db:
            row = db.execute("SELECT * FROM accounts WHERE email=?", (form.email,)).fetchone()
            password = form.password.get_secret_value()
            if not row:
                hasher.hash(password)
            if not row or not matches(row["password_hash"], password):
                raise HTTPException(401, "Check your email and password.")
            return issue(db, row, form.remember, request, response)

    @router.post("/profile")
    def update(form: Update, request: Request):
        owner = require(repo, request)["owner"]
        with closing(repo._connect()) as db, db:
            if not db.execute("UPDATE accounts SET profile=?, version=version+1 WHERE owner=? AND version=?",
                              (form.profile.model_dump_json(), owner, form.version)).rowcount:
                raise HTTPException(409, "Profile changed. Reopen your profile.")
            return public(db.execute("SELECT * FROM accounts WHERE owner=?", (owner,)).fetchone())

    @router.post("/logout")
    def logout(request: Request, response: Response):
        row = account(repo, request)
        if row:
            clear_draft(row["owner"])
        with closing(repo._connect()) as db, db:
            db.execute("DELETE FROM credentials WHERE digest=?", (digest(request.cookies.get(COOKIE, "")),))
        response.delete_cookie(COOKIE, path="/sample")
        return {"signed_out": True}

    @router.post("/delete")
    def remove(form: Removal, request: Request, response: Response):
        row = require(repo, request)
        if not matches(row["password_hash"], form.password.get_secret_value()):
            raise HTTPException(403, "Password incorrect.")
        with closing(repo._connect()) as db, db:
            db.execute("DELETE FROM trips WHERE owner_id=?", (row["owner"],))
            db.execute("DELETE FROM verification WHERE email=?", (row["email"],))
            db.execute("DELETE FROM accounts WHERE owner=?", (row["owner"],))
        clear_draft(row["owner"])
        response.delete_cookie(COOKIE, path="/sample")
        return {"deleted": True}

    return router
