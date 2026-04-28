"""Database connection layer — Supabase (PostgreSQL via psycopg2)."""

import os
import psycopg2
import psycopg2.extras
from dotenv import load_dotenv

load_dotenv()


class Database:
    """Lightweight wrapper around a psycopg2 connection."""

    def __init__(self):
        self.conn = psycopg2.connect(
            os.environ["DATABASE_URL"],
            cursor_factory=psycopg2.extras.RealDictCursor,
        )
        self.conn.autocommit = False

    # ── helpers ──────────────────────────────────────────────
    def _cursor(self):
        return self.conn.cursor()

    def close(self):
        self.conn.close()

    # ── query shortcuts (always return dicts) ────────────────
    def fetchall(self, sql, params=None):
        cur = self._cursor()
        cur.execute(sql, params)
        rows = cur.fetchall()
        # Convert RealDictRow to plain dict for compatibility
        return [dict(r) for r in rows]

    def fetchone(self, sql, params=None):
        cur = self._cursor()
        cur.execute(sql, params)
        row = cur.fetchone()
        return dict(row) if row else None

    def execute(self, sql, params=None):
        cur = self._cursor()
        cur.execute(sql, params)
        self.conn.commit()

    def commit(self):
        self.conn.commit()

    def rollback(self):
        self.conn.rollback()
