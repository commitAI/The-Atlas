"""Transactional USD spend reservations for Atlas experiments.

Amounts are stored as integer micro-USD. Unknown provider outcomes remain
reserved until reconciled; this module does not itself dispatch provider calls.
"""
from __future__ import annotations

from contextlib import contextmanager
from decimal import Decimal, InvalidOperation
import time

from .database import connect_database, is_postgres

_SCALE = Decimal("1000000")


def _microusd(value, field: str) -> int:
    if isinstance(value, bool) or value is None:
        raise ValueError(f"{field} must be a non-negative USD amount")
    try:
        amount = Decimal(str(value))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"{field} must be a non-negative USD amount") from exc
    if not amount.is_finite() or amount < 0:
        raise ValueError(f"{field} must be a finite non-negative USD amount")
    scaled = amount * _SCALE
    if scaled != scaled.to_integral_value():
        raise ValueError(f"{field} supports at most six decimal places")
    return int(scaled)


def _usd(value: int) -> str:
    return format(Decimal(value) / _SCALE, ".6f")


class SpendBudget:
    """Atomic objective budgets and idempotent per-experiment reservations."""

    def __init__(self, db_path: str):
        self.db_path = str(db_path)
        with self._session() as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS experiment_spend_budgets(
                    objective_id TEXT PRIMARY KEY,
                    budget_microusd BIGINT NOT NULL CHECK(budget_microusd >= 0),
                    created_at REAL NOT NULL
                );
                CREATE TABLE IF NOT EXISTS experiment_spend_reservations(
                    experiment_id TEXT PRIMARY KEY,
                    objective_id TEXT NOT NULL,
                    reserved_microusd BIGINT NOT NULL CHECK(reserved_microusd >= 0),
                    actual_microusd BIGINT,
                    status TEXT NOT NULL CHECK(status IN ('reserved','unknown','settled','released')),
                    provider TEXT,
                    request_id TEXT,
                    cost_source TEXT,
                    resolution_json TEXT,
                    resolved_by TEXT,
                    resolved_at REAL,
                    created_at REAL NOT NULL,
                    updated_at REAL NOT NULL,
                    FOREIGN KEY(objective_id) REFERENCES experiment_spend_budgets(objective_id)
                );
                CREATE INDEX IF NOT EXISTS spend_reservations_objective
                    ON experiment_spend_reservations(objective_id,status);
            """)
            db.commit()

            columns = ({row[1] for row in db.execute("PRAGMA table_info(experiment_spend_reservations)")}
                       if not is_postgres(self.db_path) else
                       {row["column_name"] for row in db.execute(
                           "SELECT column_name FROM information_schema.columns WHERE table_name='experiment_spend_reservations'"
                       ).fetchall()})
            for column, sql_type in (("resolution_json", "TEXT"), ("resolved_by", "TEXT"),
                                     ("resolved_at", "REAL" if not is_postgres(self.db_path) else "DOUBLE PRECISION")):
                if column not in columns:
                    db.execute(f"ALTER TABLE experiment_spend_reservations ADD COLUMN {column} {sql_type}")
            db.commit()

    @contextmanager
    def _session(self):
        db = connect_database(self.db_path, timeout=30)
        try:
            if not is_postgres(self.db_path):
                db.execute("PRAGMA foreign_keys=ON")
                db.execute("PRAGMA journal_mode=WAL")
            yield db
        finally:
            db.close()

    def set_budget(self, objective_id: str, max_cost_usd) -> dict:
        if not isinstance(objective_id, str) or not objective_id.strip():
            raise ValueError("objective_id is required")
        budget = _microusd(max_cost_usd, "max_cost_usd")
        now = time.time()
        with self._session() as db:
            db.execute("BEGIN IMMEDIATE")
            lock = " FOR UPDATE" if is_postgres(self.db_path) else ""
            row = db.execute(
                "SELECT budget_microusd FROM experiment_spend_budgets WHERE objective_id=?" + lock,
                (objective_id,),
            ).fetchone()
            if row is None:
                db.execute(
                    "INSERT INTO experiment_spend_budgets VALUES(?,?,?)",
                    (objective_id, budget, now),
                )
            else:
                totals = self._totals(db, objective_id)
                committed = totals["settled_microusd"] + totals["reserved_microusd"]
                if budget < committed:
                    raise ValueError("new budget cannot be lower than settled spend plus active reservations")
                db.execute(
                    "UPDATE experiment_spend_budgets SET budget_microusd=? WHERE objective_id=?",
                    (budget, objective_id),
                )
            db.commit()
        return self.status(objective_id)

    @staticmethod
    def _totals(db, objective_id: str) -> dict:
        row = db.execute("""
            SELECT
              COALESCE(SUM(CASE WHEN status='settled' THEN actual_microusd ELSE 0 END),0) AS settled,
              COALESCE(SUM(CASE WHEN status IN ('reserved','unknown') THEN reserved_microusd ELSE 0 END),0) AS reserved
            FROM experiment_spend_reservations WHERE objective_id=?
        """, (objective_id,)).fetchone()
        return {"settled_microusd": int(row["settled"]), "reserved_microusd": int(row["reserved"])}

    def reserve(self, objective_id: str, experiment_id: str, max_request_cost_usd,
                *, provider: str | None = None) -> dict:
        if not isinstance(objective_id, str) or not objective_id.strip():
            raise ValueError("objective_id is required")
        if not isinstance(experiment_id, str) or not experiment_id.strip():
            raise ValueError("experiment_id is required")
        amount = _microusd(max_request_cost_usd, "max_request_cost_usd")
        now = time.time()
        with self._session() as db:
            db.execute("BEGIN IMMEDIATE")
            self.reserve_in_transaction(db, objective_id, experiment_id, amount,
                                        provider=provider, amount_is_microusd=True, now=now)
            db.commit()
        return self.reservation(experiment_id)

    def reserve_in_transaction(self, db, objective_id: str, experiment_id: str,
                               amount, *, provider: str | None = None,
                               amount_is_microusd: bool = False, now: float | None = None) -> dict:
        """Reserve using a caller-owned transaction (e.g. atomic coordinator claim)."""
        if not isinstance(objective_id, str) or not objective_id.strip():
            raise ValueError("objective_id is required")
        if not isinstance(experiment_id, str) or not experiment_id.strip():
            raise ValueError("experiment_id is required")
        amount = int(amount) if amount_is_microusd else _microusd(amount, "max_request_cost_usd")
        if amount <= 0:
            raise ValueError("reservation must be a positive USD amount")
        now = time.time() if now is None else now
        lock = " FOR UPDATE" if is_postgres(self.db_path) else ""
        budget_row = db.execute(
            "SELECT budget_microusd FROM experiment_spend_budgets WHERE objective_id=?" + lock,
            (objective_id,),
        ).fetchone()
        if budget_row is None:
            raise ValueError("objective has no configured spend budget")
        existing = db.execute(
            "SELECT * FROM experiment_spend_reservations WHERE experiment_id=?",
            (experiment_id,),
        ).fetchone()
        if existing is not None:
            if existing["objective_id"] != objective_id or int(existing["reserved_microusd"]) != amount:
                raise ValueError("experiment already has a different spend reservation")
            if existing["status"] != "reserved":
                raise ValueError(
                    "reservation may already have been dispatched; reconcile it before another attempt"
                )
            return dict(existing)
        totals = self._totals(db, objective_id)
        committed = totals["settled_microusd"] + totals["reserved_microusd"]
        if committed + amount > int(budget_row["budget_microusd"]):
            raise ValueError("objective spend budget would be exceeded")
        db.execute("""
            INSERT INTO experiment_spend_reservations
            (experiment_id,objective_id,reserved_microusd,actual_microusd,status,
             provider,request_id,cost_source,created_at,updated_at)
            VALUES(?,?,?,NULL,'reserved',?,NULL,NULL,?,?)
        """, (experiment_id, objective_id, amount, provider, now, now))
        return self.reservation_in_transaction(db, experiment_id)

    @staticmethod
    def reservation_in_transaction(db, experiment_id: str) -> dict:
        row = db.execute(
            "SELECT * FROM experiment_spend_reservations WHERE experiment_id=?",
            (experiment_id,),
        ).fetchone()
        if row is None:
            raise KeyError("spend reservation not found")
        item = dict(row)
        item["reserved_cost_usd"] = _usd(int(item.pop("reserved_microusd")))
        actual = item.pop("actual_microusd")
        item["actual_cost_usd"] = None if actual is None else _usd(int(actual))
        return item

    def mark_unknown(self, experiment_id: str, *, request_id: str | None = None) -> dict:
        """Keep the full reservation held when provider outcome/cost is unknown."""
        now = time.time()
        with self._session() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute(
                "SELECT status FROM experiment_spend_reservations WHERE experiment_id=?",
                (experiment_id,),
            ).fetchone()
            if row is None:
                raise KeyError("spend reservation not found")
            if row["status"] in ("settled", "released"):
                raise ValueError("finalized reservation cannot become unknown")
            db.execute("""
                UPDATE experiment_spend_reservations
                SET status='unknown',request_id=COALESCE(?,request_id),updated_at=?
                WHERE experiment_id=?
            """, (request_id, now, experiment_id))
            db.commit()
        return self.reservation(experiment_id)

    def settle(self, experiment_id: str, actual_cost_usd, *, cost_source: str,
               authoritative: bool, request_id: str | None = None) -> dict:
        """Settle only from explicitly authoritative provider/billing metadata."""
        if authoritative is not True:
            raise ValueError("cost must be explicitly marked authoritative")
        if not isinstance(cost_source, str) or not cost_source.strip():
            raise ValueError("cost_source is required")
        actual = _microusd(actual_cost_usd, "actual_cost_usd")
        now = time.time()
        with self._session() as db:
            db.execute("BEGIN IMMEDIATE")
            lock = " FOR UPDATE" if is_postgres(self.db_path) else ""
            row = db.execute(
                "SELECT * FROM experiment_spend_reservations WHERE experiment_id=?" + lock,
                (experiment_id,),
            ).fetchone()
            if row is None:
                raise KeyError("spend reservation not found")
            if row["status"] == "settled":
                if int(row["actual_microusd"]) != actual:
                    raise ValueError("reservation was already settled at a different amount")
                db.commit()
                return self.reservation(experiment_id)
            if row["status"] == "released":
                raise ValueError("released reservation cannot be settled")
            db.execute("""
                UPDATE experiment_spend_reservations
                SET status='settled',actual_microusd=?,cost_source=?,
                    request_id=COALESCE(?,request_id),updated_at=?
                WHERE experiment_id=?
            """, (actual, cost_source.strip(), request_id, now, experiment_id))
            db.commit()
        return self.reservation(experiment_id)

    def release(self, experiment_id: str, *, confirmed_not_submitted: bool) -> dict:
        """Release only when it is positively established no provider request was sent."""
        if confirmed_not_submitted is not True:
            raise ValueError("release requires confirmation that no provider request was submitted")
        now = time.time()
        with self._session() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute(
                "SELECT status FROM experiment_spend_reservations WHERE experiment_id=?",
                (experiment_id,),
            ).fetchone()
            if row is None:
                raise KeyError("spend reservation not found")
            if row["status"] in ("settled", "unknown"):
                raise ValueError("settled or unknown reservation cannot be released")
            db.execute(
                "UPDATE experiment_spend_reservations SET status='released',updated_at=? WHERE experiment_id=?",
                (now, experiment_id),
            )
            db.commit()
        return self.reservation(experiment_id)

    def resolve_unknown_not_submitted(self, experiment_id: str, *, evidence: dict,
                                      resolved_by: str) -> dict:
        """Release an unknown reservation only with auditable pre-send evidence."""
        if not isinstance(evidence, dict):
            raise ValueError("resolution evidence must be an object")
        if evidence.get("kind") != "transport_failure_before_request_write":
            raise ValueError("evidence kind must establish failure before request write")
        reference, detail = evidence.get("reference"), evidence.get("detail")
        if not isinstance(reference, str) or not reference.strip() or len(reference) > 500:
            raise ValueError("evidence reference is required and must be at most 500 characters")
        if not isinstance(detail, str) or not detail.strip() or len(detail) > 2000:
            raise ValueError("evidence detail is required and must be at most 2000 characters")
        if not isinstance(resolved_by, str) or not resolved_by.strip() or len(resolved_by) > 128:
            raise ValueError("resolved_by is required and must be at most 128 characters")
        import json
        now = time.time()
        encoded = json.dumps({"kind": evidence["kind"], "reference": reference.strip(),
                              "detail": detail.strip()}, sort_keys=True)
        with self._session() as db:
            db.execute("BEGIN IMMEDIATE")
            lock = " FOR UPDATE" if is_postgres(self.db_path) else ""
            row = db.execute(
                "SELECT status FROM experiment_spend_reservations WHERE experiment_id=?" + lock,
                (experiment_id,),
            ).fetchone()
            if row is None:
                raise KeyError("spend reservation not found")
            if row["status"] != "unknown":
                raise ValueError("only unknown reservations can use evidence-backed resolution")
            db.execute("""
                UPDATE experiment_spend_reservations
                SET status='released',resolution_json=?,resolved_by=?,resolved_at=?,updated_at=?
                WHERE experiment_id=? AND status='unknown'
            """, (encoded, resolved_by.strip(), now, now, experiment_id))
            db.commit()
        return self.reservation(experiment_id)

    def reservation(self, experiment_id: str) -> dict:
        with self._session() as db:
            row = db.execute(
                "SELECT * FROM experiment_spend_reservations WHERE experiment_id=?",
                (experiment_id,),
            ).fetchone()
            if row is None:
                raise KeyError("spend reservation not found")
            item = dict(row)
        item["reserved_cost_usd"] = _usd(int(item.pop("reserved_microusd")))
        actual = item.pop("actual_microusd")
        item["actual_cost_usd"] = None if actual is None else _usd(int(actual))
        if item.get("resolution_json"):
            import json
            item["resolution_evidence"] = json.loads(item.pop("resolution_json"))
        else:
            item.pop("resolution_json", None)
        return item

    def status(self, objective_id: str) -> dict:
        with self._session() as db:
            budget_row = db.execute(
                "SELECT budget_microusd FROM experiment_spend_budgets WHERE objective_id=?",
                (objective_id,),
            ).fetchone()
            if budget_row is None:
                raise KeyError("objective spend budget not found")
            totals = self._totals(db, objective_id)
            budget = int(budget_row["budget_microusd"])
        remaining = budget - totals["settled_microusd"] - totals["reserved_microusd"]
        return {
            "objective_id": objective_id,
            "max_cost_usd": _usd(budget),
            "settled_cost_usd": _usd(totals["settled_microusd"]),
            "reserved_cost_usd": _usd(totals["reserved_microusd"]),
            "remaining_cost_usd": _usd(max(0, remaining)),
            "over_budget": remaining < 0,
        }
