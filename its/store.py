"""Pseudonymous learner data store (SQLite). No names or e-mail addresses are collected."""
from __future__ import annotations

import json
import re
import sqlite3
import time
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "its.db"
PSEUDONYM_RE = re.compile(r"^[A-Za-z0-9_-]{3,20}$")


class Store:
    def __init__(self, path: Path | str = DB_PATH):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(str(self.path), check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS learners(id TEXT PRIMARY KEY, created REAL);
            CREATE TABLE IF NOT EXISTS mastery(learner TEXT, concept TEXT, p REAL,
                                               PRIMARY KEY(learner, concept));
            CREATE TABLE IF NOT EXISTS attempts(id INTEGER PRIMARY KEY AUTOINCREMENT, learner TEXT,
                question TEXT, concept TEXT, answer TEXT, correct INTEGER, misconceptions TEXT,
                hints_used INTEGER, p_before REAL, p_after REAL, ts REAL);
        """)

    @staticmethod
    def valid_pseudonym(name: str) -> bool:
        return bool(name) and bool(PSEUDONYM_RE.match(name))

    def ensure_learner(self, lid: str):
        self.db.execute("INSERT OR IGNORE INTO learners VALUES(?, ?)", (lid, time.time()))
        self.db.commit()

    def mastery(self, lid: str) -> dict[str, float]:
        return {r["concept"]: r["p"] for r in
                self.db.execute("SELECT concept, p FROM mastery WHERE learner=?", (lid,))}

    def set_mastery(self, lid: str, concept: str, p: float):
        self.db.execute("INSERT OR REPLACE INTO mastery VALUES(?, ?, ?)", (lid, concept, p))
        self.db.commit()

    def log_attempt(self, lid, question, concept, answer, correct, misconceptions, hints_used, p_before, p_after):
        self.db.execute(
            "INSERT INTO attempts(learner, question, concept, answer, correct, misconceptions, hints_used,"
            " p_before, p_after, ts) VALUES(?,?,?,?,?,?,?,?,?,?)",
            (lid, question, concept, answer[:40], int(correct), json.dumps(misconceptions), hints_used,
             p_before, p_after, time.time()))
        self.db.commit()

    def attempts(self, lid: str) -> list[dict]:
        return [dict(r) for r in self.db.execute(
            "SELECT * FROM attempts WHERE learner=? ORDER BY id", (lid,))]

    def correctly_answered(self, lid: str, concept: str) -> set[str]:
        return {r["question"] for r in self.db.execute(
            "SELECT question FROM attempts WHERE learner=? AND concept=? AND correct=1", (lid, concept))}

    def recent_misconceptions(self, lid: str, n: int = 3) -> list[str]:
        out = []
        for r in self.db.execute(
                "SELECT misconceptions FROM attempts WHERE learner=? ORDER BY id DESC LIMIT ?", (lid, n)):
            for m in json.loads(r["misconceptions"] or "[]"):
                if m not in out:
                    out.append(m)
        return out

    def export(self, lid: str) -> dict:
        return {"learner": lid, "mastery": self.mastery(lid), "attempts": self.attempts(lid)}

    def delete(self, lid: str):
        for table, col in (("attempts", "learner"), ("mastery", "learner"), ("learners", "id")):
            self.db.execute(f"DELETE FROM {table} WHERE {col}=?", (lid,))
        self.db.commit()
