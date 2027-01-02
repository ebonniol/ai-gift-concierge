"""SQLite guest repository. Every child query is scoped through an owned recipient."""
from contextlib import contextmanager, closing
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import os
import secrets
import sqlite3
from typing import Protocol, ContextManager

from fastapi import HTTPException

MIGRATIONS = [
    """
    CREATE TABLE shoppers(
      id TEXT PRIMARY KEY, digest TEXT NOT NULL UNIQUE, created TEXT NOT NULL,
      expires TEXT NOT NULL, memory INTEGER NOT NULL CHECK(memory IN (0,1)),
      reminders INTEGER NOT NULL CHECK(reminders IN (0,1)), zone TEXT NOT NULL,
      mode TEXT NOT NULL, weight REAL NOT NULL, half_life INTEGER NOT NULL);
    CREATE TABLE recipients(
      id TEXT PRIMARY KEY, owner TEXT NOT NULL REFERENCES shoppers(id) ON DELETE CASCADE,
      name TEXT NOT NULL, nickname TEXT, relationship TEXT NOT NULL, age INTEGER CHECK(age BETWEEN 0 AND 125),
      created TEXT NOT NULL, modified TEXT NOT NULL);
    CREATE TABLE preferences(
      id TEXT PRIMARY KEY, recipient TEXT NOT NULL REFERENCES recipients(id) ON DELETE CASCADE,
      topic TEXT NOT NULL, polarity INTEGER NOT NULL CHECK(polarity IN (-1,1)),
      strength REAL NOT NULL CHECK(strength BETWEEN 0 AND 1),
      confidence REAL NOT NULL CHECK(confidence BETWEEN 0 AND 1), source TEXT NOT NULL,
      status TEXT NOT NULL CHECK(status IN ('pending','confirmed','rejected','superseded')),
      first_seen TEXT NOT NULL,last_seen TEXT NOT NULL, session_id TEXT NOT NULL, occasion TEXT,
      UNIQUE(recipient,session_id,source,topic));
    CREATE UNIQUE INDEX confirmed_topic ON preferences(recipient,topic) WHERE status='confirmed';
    CREATE TABLE gifts(
      id TEXT PRIMARY KEY, recipient TEXT NOT NULL REFERENCES recipients(id) ON DELETE CASCADE,
      request_id TEXT NOT NULL, product_id TEXT, description TEXT NOT NULL, occasion TEXT,
      status TEXT NOT NULL CHECK(status IN ('selected','planned','given','cancelled')),
      day TEXT NOT NULL, notes TEXT, reaction TEXT, created TEXT NOT NULL, modified TEXT NOT NULL,
      UNIQUE(recipient,request_id));
    CREATE TABLE occasions(
      id TEXT PRIMARY KEY, recipient TEXT NOT NULL REFERENCES recipients(id) ON DELETE CASCADE,
      kind TEXT NOT NULL, month INTEGER NOT NULL CHECK(month BETWEEN 1 AND 12),
      day INTEGER NOT NULL CHECK(day BETWEEN 1 AND 31), year INTEGER,
      annual INTEGER NOT NULL, lead INTEGER NOT NULL CHECK(lead BETWEEN 0 AND 365),
      reminder INTEGER NOT NULL, created TEXT NOT NULL, modified TEXT NOT NULL);
    """,
    """
    CREATE INDEX by_owner ON recipients(owner,name);
    CREATE INDEX evidence_time ON preferences(recipient,last_seen);
    CREATE INDEX gift_date ON gifts(recipient,day);
    CREATE INDEX event_date ON occasions(recipient,month,day);
    CREATE INDEX expiry ON shoppers(expires);
    """,
    """
    CREATE TABLE invitations(
      id TEXT PRIMARY KEY, digest TEXT UNIQUE NOT NULL, manager TEXT NOT NULL,
      owner TEXT REFERENCES shoppers(id) ON DELETE CASCADE,
      recipient TEXT REFERENCES recipients(id) ON DELETE CASCADE,
      created TEXT NOT NULL, expires TEXT NOT NULL, revoked INTEGER NOT NULL DEFAULT 0,
      message TEXT NOT NULL, choices TEXT NOT NULL);
    CREATE INDEX invites_owner ON invitations(manager);
    CREATE INDEX invites_expiry ON invitations(expires);
    CREATE TABLE votes(
      invitation TEXT NOT NULL REFERENCES invitations(id) ON DELETE CASCADE,
      reviewer TEXT NOT NULL, choice INTEGER NOT NULL CHECK(choice BETWEEN 0 AND 2),
      comment TEXT NOT NULL, modified TEXT NOT NULL, PRIMARY KEY(invitation,reviewer));
    CREATE TABLE gift_states(
      id TEXT PRIMARY KEY, recipient TEXT NOT NULL REFERENCES recipients(id) ON DELETE CASCADE,
      request_id TEXT NOT NULL, product_id TEXT, description TEXT NOT NULL, occasion TEXT,
      status TEXT NOT NULL CHECK(status IN ('saved','selected','planned','given','cancelled')),
      day TEXT NOT NULL, notes TEXT, reaction TEXT, created TEXT NOT NULL, modified TEXT NOT NULL,
      UNIQUE(recipient,request_id));
    INSERT INTO gift_states SELECT * FROM gifts;
    DROP TABLE gifts;
    ALTER TABLE gift_states RENAME TO gifts;
    CREATE INDEX gift_date ON gifts(recipient,day);
    """,
]


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def uid() -> str:
    return secrets.token_hex(16)


def digest(token: str) -> str:
    return sha256(token.encode()).hexdigest()


class Unit(Protocol):
    def get(self, table: str, key: str) -> dict: ...
    def list(self, table: str, recipient: str | None = None) -> list[dict]: ...
    def insert(self, table: str, values: dict) -> dict: ...
    def update(self, table: str, key: str, values: dict) -> dict: ...
    def delete(self, table: str, key: str) -> None: ...


class Repository(Protocol):
    def transaction(self, owner: str) -> ContextManager[Unit]: ...
    def identify(self, token: str) -> str | None: ...
    def register(self, token: str, values: dict) -> str: ...


class ScopedUnit:
    # Table and column identifiers come exclusively from repository callers.
    def __init__(self, db, owner):
        self.db,self.owner = db,owner

    def scope(self, table):
        if table=="shoppers":
            return "id=?"
        if table=="recipients":
            return "owner=?"
        if table not in ("preferences","gifts","occasions"):
            raise ValueError("Invalid collection")
        return "recipient IN (SELECT id FROM recipients WHERE owner=?)"

    def get(self, table, key):
        row = self.db.execute(f"SELECT * FROM {table} WHERE {self.scope(table)} AND id=?",(self.owner,key)).fetchone()
        if row is None:
            raise HTTPException(404,"Record unavailable")
        return dict(row)

    def list(self, table, recipient=None):
        query = f"SELECT * FROM {table} WHERE {self.scope(table)}"
        args = [self.owner]
        if recipient is not None:
            self.get("recipients",recipient)
            query += " AND recipient=?"
            args.append(recipient)
        return [dict(r) for r in self.db.execute(query+" ORDER BY rowid",args)]

    def insert(self, table, values):
        if table=="recipients":
            values = dict(values,owner=self.owner)
        else:
            self.get("recipients",values["recipient"])
        values=dict(values,id=uid())
        self.db.execute(f"INSERT INTO {table} ({','.join(values)}) VALUES ({','.join('?' for _ in values)})",list(values.values()))
        return self.get(table,values["id"])

    def update(self, table, key, values):
        self.get(table,key)
        if {"owner","recipient","id","digest"} & values.keys():
            raise ValueError("Immutable key")
        changes = ",".join(k+"=?" for k in values)
        self.db.execute(f"UPDATE {table} SET {changes} WHERE {self.scope(table)} AND id=?",[*values.values(),self.owner,key])
        return self.get(table,key)

    def delete(self, table, key):
        self.get(table,key)
        self.db.execute(f"DELETE FROM {table} WHERE {self.scope(table)} AND id=?",(self.owner,key))


class SQLite:
    def __init__(self, path):
        self.path=Path(path)
        self.path.parent.mkdir(parents=True,exist_ok=True)
        with closing(self.connect()) as db:
            version=db.execute("PRAGMA user_version").fetchone()[0]
            if version>len(MIGRATIONS):
                raise RuntimeError("Database schema is newer than this application")
            for n, script in enumerate(MIGRATIONS[version:],version+1):
                db.executescript(f"BEGIN IMMEDIATE;{script} PRAGMA user_version={n};COMMIT;")
            db.execute("DELETE FROM shoppers WHERE expires<=?",(now(),))
            db.execute("DELETE FROM invitations WHERE expires<=?",(now(),))
            db.commit()

    def connect(self):
        db=sqlite3.connect(self.path,timeout=5)
        db.row_factory=sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("PRAGMA secure_delete=ON")
        return db

    def identify(self, token):
        if not token:
            return None
        with closing(self.connect()) as db:
            row=db.execute("SELECT id FROM shoppers WHERE digest=? AND expires>?",(digest(token),now())).fetchone()
            return row[0] if row else None

    def register(self, token, values):
        key=uid()
        with closing(self.connect()) as db, db:
            db.execute("DELETE FROM shoppers WHERE expires<=?",(now(),))
            db.execute("INSERT INTO shoppers(id,digest,created,expires,memory,reminders,zone,mode,weight,half_life) "
                       "VALUES (?,?,?,?,?,?,?,?,?,?)",(key,digest(token),now(),values["expires"],values["memory"],
                       values["reminders"],values["zone"],values["mode"],values["weight"],values["half_life"]))
        return key

    @contextmanager
    def transaction(self, owner):
        with closing(self.connect()) as db,db:
            db.execute("BEGIN IMMEDIATE")
            if not owner or not db.execute("SELECT 1 FROM shoppers WHERE id=? AND expires>?",(owner,now())).fetchone():
                raise HTTPException(401,"Guest memory unavailable")
            yield ScopedUnit(db,owner)


def default_repo() -> Repository:
    return SQLite(os.getenv("GIFT_DB",str(Path(__file__).resolve().parents[1]/"private"/"guests.sqlite3")))
