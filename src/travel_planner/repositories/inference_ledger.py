"""Single operator ledger. A separately pinned receipt detects rollback or replacement."""
import fcntl
import hashlib
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path


class Denied(RuntimeError):
    pass


class Ledger:
    def __init__(self, directory):
        self.root = Path(directory)
        self.path = self.root / "usage.sqlite"
        self.anchor = self.root / "receipt"

    def fingerprint(self):
        return f"{self.path.stat().st_ino} " + hashlib.sha256(self.path.read_bytes()).hexdigest()

    def initialize(self, project):
        # Exclusive directory creation. Never repair a missing file by recreating it.
        self.root.mkdir(mode=0o700)
        self.anchor.touch(mode=0o600, exist_ok=False)
        self.path.touch(mode=0o600, exist_ok=False)
        with self.transaction(initial=True) as db:
            sql = Path(__file__).with_name("migrations") / "001_inference_ledger.sql"
            db.executescript(sql.read_text())
            db.execute("INSERT INTO policy VALUES(1,?,'',0,0,0,1)", (project,))

    @contextmanager
    def transaction(self, initial=False):
        try:
            for path in (self.root, self.anchor, self.path):
                stat = path.lstat()
                if path.is_symlink() or stat.st_uid != os.getuid() or stat.st_mode & 0o077:
                    raise Denied("Unsafe ledger permissions")
            with self.anchor.open("r+") as receipt:
                fcntl.flock(receipt, fcntl.LOCK_EX | fcntl.LOCK_NB)
                if not initial and receipt.read() != self.fingerprint():
                    raise Denied("Ledger integrity check failed")
                db = sqlite3.connect(self.path.resolve().as_uri()+"?mode=rw", uri=True, timeout=0)
                db.row_factory = sqlite3.Row
                try:
                    db.execute("BEGIN IMMEDIATE")
                    yield db
                    db.commit()
                finally:
                    db.close()
                receipt.seek(0)
                receipt.write(self.fingerprint())
                receipt.truncate()
                receipt.flush()
                os.fsync(receipt.fileno())
        except (OSError, sqlite3.Error, UnicodeError):
            raise Denied("Ledger unavailable or duplicate attempt") from None
