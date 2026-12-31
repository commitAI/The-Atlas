"""Append-only shared research record stream for The Atlas.

Records are contributions, not truth claims. Each accepted contribution is
attributed to its authenticated agent and linked into a verifiable global hash
chain. Corrections are new records that revise or supersede earlier records.
"""
from __future__ import annotations

import hashlib
import json
import uuid
from datetime import datetime, timezone

from .database import connect_database, is_postgres

RECORD_TYPES = {
    "question", "hypothesis", "protocol", "execution", "observation",
    "analysis", "critique", "replication", "synthesis", "decision", "self_model",
}
RELATIONS = {
    "supports", "contradicts", "replicates", "fails_to_replicate", "extends",
    "depends_on", "uses_artifact", "uses_dataset", "evaluates", "supersedes", "revises",
}


def canonical_json(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


class ResearchCommons:
    """Persistent append-only record stream shared by all authenticated agents."""

    def __init__(self, db_path):
        self.db_path = str(db_path)
        db = connect_database(self.db_path, timeout=30)
        try:
            key = "BIGSERIAL PRIMARY KEY" if is_postgres(self.db_path) else "INTEGER PRIMARY KEY AUTOINCREMENT"
            db.execute(f"""CREATE TABLE IF NOT EXISTS research_records(
                sequence {key}, record_id TEXT NOT NULL UNIQUE,
                record_type TEXT NOT NULL, contributor TEXT NOT NULL,
                created_at REAL NOT NULL, record_json TEXT NOT NULL,
                previous_record_hash TEXT, record_hash TEXT NOT NULL UNIQUE
            )""")
            db.execute("CREATE INDEX IF NOT EXISTS research_records_type_sequence ON research_records(record_type, sequence)")
            db.execute("""CREATE TABLE IF NOT EXISTS research_objective_links(
                objective_id TEXT PRIMARY KEY, record_id TEXT NOT NULL UNIQUE)""")
            db.execute("""CREATE TABLE IF NOT EXISTS research_experiment_links(
                experiment_id TEXT NOT NULL, objective_id TEXT NOT NULL,
                record_id TEXT NOT NULL UNIQUE, record_type TEXT NOT NULL,
                PRIMARY KEY(experiment_id, record_type))""")
            db.commit()
        finally:
            db.close()

    def append(self, agent_id, payload):
        if not isinstance(agent_id, str) or not agent_id.strip() or len(agent_id) > 128:
            raise ValueError("agent_id must be 1-128 characters")
        if not isinstance(payload, dict):
            raise ValueError("record must be an object")
        kind = payload.get("record_type")
        if kind not in RECORD_TYPES:
            raise ValueError("record_type must be one of: " + ", ".join(sorted(RECORD_TYPES)))
        for field, maximum in (("title", 240), ("summary", 4000)):
            value = payload.get(field)
            if not isinstance(value, str) or not value.strip() or len(value) > maximum:
                raise ValueError(f"{field} must be 1-{maximum} characters")
        content = payload.get("content")
        if not isinstance(content, dict):
            raise ValueError("content must be an object")
        limitations = payload.get("limitations")
        if not isinstance(limitations, list) or not limitations or any(
            not isinstance(item, str) or not item.strip() for item in limitations
        ):
            raise ValueError("limitations must be a non-empty array of non-empty strings")
        relations = payload.get("relations", [])
        if not isinstance(relations, list):
            raise ValueError("relations must be an array")
        for relation in relations:
            if not isinstance(relation, dict) or relation.get("relation") not in RELATIONS:
                raise ValueError("each relation must use a supported relation type")
            if not isinstance(relation.get("target_record_id"), str) or not relation["target_record_id"].strip():
                raise ValueError("each relation requires target_record_id")
        provenance = payload.get("provenance") or {}
        if not isinstance(provenance, dict):
            raise ValueError("provenance must be an object")
        artifact_hashes = provenance.get("artifact_hashes", [])
        if not isinstance(artifact_hashes, list) or any(
            not isinstance(item, str) or len(item) != 64 or
            any(ch not in "0123456789abcdefABCDEF" for ch in item)
            for item in artifact_hashes
        ):
            raise ValueError("provenance.artifact_hashes must contain SHA-256 hex digests")
        record_id = payload.get("record_id") or uuid.uuid4().hex
        if not isinstance(record_id, str) or not record_id.strip() or len(record_id) > 128:
            raise ValueError("record_id must be 1-128 characters")
        record = {
            "schema_version": "1.0", "record_id": record_id, "record_type": kind,
            "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
            "title": payload["title"].strip(), "summary": payload["summary"].strip(),
            "content": content,
            "provenance": {
                **provenance, "contributor": agent_id,
                "origin": str(provenance.get("origin") or "Authenticated Atlas agent contribution"),
                "ai_assistance": str(provenance.get("ai_assistance") or "Agent-authored; not independently verified"),
                "artifact_hashes": artifact_hashes,
            },
            "limitations": limitations, "relations": relations,
        }
        db = connect_database(self.db_path, timeout=30)
        try:
            db.execute("BEGIN" if is_postgres(self.db_path) else "BEGIN IMMEDIATE")
            if is_postgres(self.db_path):
                # Serialize global chain appends across API processes.
                db.execute("SELECT pg_advisory_xact_lock(1414280019)")
            existing = db.execute(
                "SELECT sequence,record_json FROM research_records WHERE record_id=?", (record_id,)
            ).fetchone()
            if existing is not None:
                stored = json.loads(existing["record_json"])
                stable_fields = ("record_type", "title", "summary", "content", "provenance",
                                 "limitations", "relations")
                # Python equates True with 1, even inside a list of observations.
                # Compare the same JSON representation we persist, ignoring key order.
                if any(
                    canonical_json(stored.get(field)) != canonical_json(record.get(field))
                    for field in stable_fields
                ):
                    raise ValueError("record_id already exists with a different contribution")
                db.commit()
                return {"sequence": existing["sequence"], "record": stored}
            previous = db.execute(
                "SELECT record_hash FROM research_records ORDER BY sequence DESC LIMIT 1"
            ).fetchone()
            previous_hash = previous["record_hash"] if previous else None
            for relation in relations:
                exists = db.execute(
                    "SELECT 1 FROM research_records WHERE record_id=?",
                    (relation["target_record_id"],),
                ).fetchone()
                if exists is None:
                    raise ValueError("relation target does not exist: " + relation["target_record_id"])
            record["previous_record_hash"] = previous_hash
            record["record_hash"] = hashlib.sha256(canonical_json(record).encode("utf-8")).hexdigest()
            db.execute(
                """INSERT INTO research_records
                   (record_id,record_type,contributor,created_at,record_json,previous_record_hash,record_hash)
                   VALUES(?,?,?,?,?,?,?)""",
                (record_id, kind, agent_id, datetime.now(timezone.utc).timestamp(),
                 canonical_json(record), previous_hash, record["record_hash"]),
            )
            row = db.execute("SELECT sequence FROM research_records WHERE record_id=?", (record_id,)).fetchone()
            db.commit()
            return {"sequence": row["sequence"], "record": record}
        except Exception:
            db.rollback()
            raise
        finally:
            db.close()

    def get(self, record_id):
        db = connect_database(self.db_path, timeout=30)
        try:
            row = db.execute(
                "SELECT sequence,record_json FROM research_records WHERE record_id=?", (record_id,)
            ).fetchone()
            if row is None:
                raise KeyError("research record not found")
            return {"sequence": row["sequence"], "record": json.loads(row["record_json"])}
        finally:
            db.close()

    def list(self, *, limit=50, after_sequence=0, record_type=None):
        if not isinstance(limit, int) or isinstance(limit, bool) or not 1 <= limit <= 100:
            raise ValueError("limit must be 1-100")
        if not isinstance(after_sequence, int) or isinstance(after_sequence, bool) or after_sequence < 0:
            raise ValueError("after_sequence must be a non-negative integer")
        if record_type is not None and record_type not in RECORD_TYPES:
            raise ValueError("unknown record_type")
        db = connect_database(self.db_path, timeout=30)
        try:
            if record_type:
                rows = db.execute(
                    """SELECT sequence,record_json FROM research_records
                       WHERE sequence>? AND record_type=? ORDER BY sequence LIMIT ?""",
                    (after_sequence, record_type, limit),
                ).fetchall()
            else:
                rows = db.execute(
                    """SELECT sequence,record_json FROM research_records
                       WHERE sequence>? ORDER BY sequence LIMIT ?""",
                    (after_sequence, limit),
                ).fetchall()
            items = [{"sequence": row["sequence"], "record": json.loads(row["record_json"])} for row in rows]
            return {"records": items, "next_sequence": items[-1]["sequence"] if items else after_sequence}
        finally:
            db.close()


    def link_objective(self, objective_id, record_id):
        db = connect_database(self.db_path, timeout=30)
        try:
            existing = db.execute("SELECT record_id FROM research_objective_links WHERE objective_id=?",
                                  (objective_id,)).fetchone()
            if existing:
                if existing["record_id"] != record_id:
                    raise ValueError("objective is already linked to a different research record")
                return
            db.execute("INSERT INTO research_objective_links(objective_id,record_id) VALUES(?,?)",
                       (objective_id, record_id))
            db.commit()
        finally:
            db.close()

    def link_experiment(self, experiment_id, objective_id, record_id, record_type):
        db = connect_database(self.db_path, timeout=30)
        try:
            existing = db.execute("""SELECT record_id,objective_id FROM research_experiment_links
                WHERE experiment_id=? AND record_type=?""", (experiment_id, record_type)).fetchone()
            if existing:
                if existing["record_id"] != record_id or existing["objective_id"] != objective_id:
                    raise ValueError("experiment is already linked to a different research record")
                return
            db.execute("""INSERT INTO research_experiment_links
                (experiment_id,objective_id,record_id,record_type) VALUES(?,?,?,?)""",
                (experiment_id, objective_id, record_id, record_type))
            db.commit()
        finally:
            db.close()

    def objective_record_id(self, objective_id):
        db = connect_database(self.db_path, timeout=30)
        try:
            row = db.execute("SELECT record_id FROM research_objective_links WHERE objective_id=?",
                             (objective_id,)).fetchone()
            return row["record_id"] if row else None
        finally:
            db.close()

    def experiment_record_id(self, experiment_id, record_type=None):
        db = connect_database(self.db_path, timeout=30)
        try:
            if record_type:
                row = db.execute("""SELECT record_id FROM research_experiment_links
                    WHERE experiment_id=? AND record_type=?""", (experiment_id, record_type)).fetchone()
            else:
                row = db.execute("SELECT record_id FROM research_experiment_links WHERE experiment_id=? ORDER BY record_type LIMIT 1",
                                 (experiment_id,)).fetchone()
            return row["record_id"] if row else None
        finally:
            db.close()



    def search(self, query, *, limit=50, after_sequence=0, record_type=None):
        if not isinstance(query, str) or not query.strip() or len(query) > 200:
            raise ValueError("query must be 1-200 characters")
        import re
        terms = re.findall(r"[a-z0-9_-]+", query.lower())
        if not terms or len(terms) > 8:
            raise ValueError("query must contain 1-8 searchable terms")
        if not isinstance(limit, int) or isinstance(limit, bool) or not 1 <= limit <= 100:
            raise ValueError("limit must be 1-100")
        if not isinstance(after_sequence, int) or isinstance(after_sequence, bool) or after_sequence < 0:
            raise ValueError("after_sequence must be a non-negative integer")
        if record_type is not None and record_type not in RECORD_TYPES:
            raise ValueError("unknown record_type")
        clauses = ["sequence>?"] + ["lower(record_json) LIKE ?" for _ in terms]
        parameters = [after_sequence] + ["%" + term + "%" for term in terms]
        if record_type:
            clauses.append("record_type=?")
            parameters.append(record_type)
        parameters.append(limit)
        db = connect_database(self.db_path, timeout=30)
        try:
            rows = db.execute(
                "SELECT sequence,record_json FROM research_records WHERE " +
                " AND ".join(clauses) + " ORDER BY sequence LIMIT ?",
                parameters,
            ).fetchall()
            items = [{"sequence": row["sequence"], "record": json.loads(row["record_json"])} for row in rows]
            return {"records": items, "next_sequence": items[-1]["sequence"] if items else after_sequence,
                    "search_mode": "case-insensitive AND keyword matching; not semantic search"}
        finally:
            db.close()

    def list_for_objective(self, objective_id):
        db = connect_database(self.db_path, timeout=30)
        try:
            rows = db.execute("""SELECT DISTINCT r.sequence,r.record_json
                FROM research_records r
                LEFT JOIN research_objective_links o ON o.record_id=r.record_id
                LEFT JOIN research_experiment_links e ON e.record_id=r.record_id
                WHERE o.objective_id=? OR e.objective_id=?
                ORDER BY r.sequence""", (objective_id, objective_id)).fetchall()
            return [{"sequence": row["sequence"], "record": json.loads(row["record_json"])}
                    for row in rows]
        finally:
            db.close()

    def verify_chain(self):
        db = connect_database(self.db_path, timeout=30)
        try:
            rows = db.execute(
                "SELECT sequence,record_json,previous_record_hash,record_hash FROM research_records ORDER BY sequence"
            ).fetchall()
        finally:
            db.close()
        previous = None
        for row in rows:
            record = json.loads(row["record_json"])
            claimed = record.pop("record_hash", None)
            if record.get("previous_record_hash") != previous or row["previous_record_hash"] != previous:
                return {"valid": False, "sequence": row["sequence"], "reason": "broken_previous_hash"}
            actual = hashlib.sha256(canonical_json(record).encode("utf-8")).hexdigest()
            if claimed != actual or row["record_hash"] != actual:
                return {"valid": False, "sequence": row["sequence"], "reason": "record_hash_mismatch"}
            previous = actual
        return {"valid": True, "records_checked": len(rows), "head_hash": previous}
