"""Database connection adapter shared by Atlas control-plane components.

SQLite remains the zero-dependency local backend. PostgreSQL is an optional
shared metadata backend for multi-machine deployments.
"""
from __future__ import annotations

import re
import sqlite3
from typing import Any


def is_postgres(dsn: str) -> bool:
    return isinstance(dsn, str) and dsn.startswith(("postgres://", "postgresql://"))


class PostgresConnection:
    """Small DB-API compatibility layer for the SQL used by Atlas.

    It deliberately implements only the connection surface Atlas needs; it is
    not intended as a general SQLite compatibility implementation.
    """
    def __init__(self, dsn: str):
        try:
            import psycopg
            from psycopg.rows import dict_row
        except ImportError as exc:
            raise RuntimeError(
                "PostgreSQL support requires the optional 'postgres' dependency: "
                "pip install '.[postgres]'"
            ) from exc
        self._connection = psycopg.connect(dsn, row_factory=dict_row, autocommit=True)

    @staticmethod
    def _sql(statement: str) -> str:
        sql = statement.strip()
        if sql.upper() == "BEGIN IMMEDIATE":
            return "BEGIN"
        if sql.upper().startswith("PRAGMA "):
            return "SELECT 1"
        ignore = bool(re.match(r"INSERT\s+OR\s+IGNORE\s+INTO\s+", sql, re.I))
        if ignore:
            sql = re.sub(r"INSERT\s+OR\s+IGNORE\s+INTO\s+", "INSERT INTO ", sql, count=1, flags=re.I)
            sql = sql.rstrip().rstrip(";") + " ON CONFLICT DO NOTHING"
        return sql.replace("?", "%s")

    def execute(self, statement: str, parameters: Any = ()):
        sql = self._sql(statement)
        if statement.strip().upper().startswith("PRAGMA "):
            return self._connection.execute("SELECT 1")
        return self._connection.execute(sql, parameters)

    def executescript(self, script: str) -> None:
        for statement in script.split(";"):
            if statement.strip():
                self.execute(statement)

    def commit(self) -> None:
        self._connection.commit()

    def rollback(self) -> None:
        self._connection.rollback()

    def close(self) -> None:
        self._connection.close()


def connect_database(dsn: str, *, timeout: int = 30):
    """Open SQLite paths or PostgreSQL DSNs using the matching driver."""
    if is_postgres(dsn):
        return PostgresConnection(dsn)
    db = sqlite3.connect(dsn, timeout=timeout)
    db.row_factory = sqlite3.Row
    return db
