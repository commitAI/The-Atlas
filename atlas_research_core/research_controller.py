"""Persistent, bounded experiment coordinator for autonomous Atlas research.

The coordinator owns lifecycle and scheduling decisions; workers execute jobs and
independent evaluators submit decisions. It never treats a worker's own claim of
success as an evaluation.
"""
from __future__ import annotations

import json
from .database import connect_database, is_postgres
from .spend_budget import SpendBudget, _microusd
from contextlib import contextmanager
import time
import uuid
from pathlib import Path
from typing import Any


class ResearchController:
    def __init__(self, db_path: str | Path):
        self.db_path = str(db_path)
        with self._session() as db:
            event_id = "BIGSERIAL PRIMARY KEY" if is_postgres(self.db_path) else "INTEGER PRIMARY KEY AUTOINCREMENT"
            db.executescript(f"""
                CREATE TABLE IF NOT EXISTS objectives(
                    id TEXT PRIMARY KEY, title TEXT NOT NULL, objective TEXT NOT NULL,
                    status TEXT NOT NULL, max_iterations INTEGER NOT NULL,
                    max_experiments INTEGER NOT NULL, max_request_cost_microusd BIGINT, created_at REAL NOT NULL,
                    completed_at REAL
                );
                CREATE TABLE IF NOT EXISTS experiments(
                    id TEXT PRIMARY KEY, objective_id TEXT NOT NULL, parent_id TEXT,
                    iteration INTEGER NOT NULL, kind TEXT NOT NULL, spec_json TEXT NOT NULL,
                    status TEXT NOT NULL, worker_id TEXT, lease_until REAL,
                    attempts INTEGER NOT NULL DEFAULT 0, result_json TEXT,
                    evaluation_json TEXT, evaluator_id TEXT, evaluation_lease_until REAL,
                    created_at REAL NOT NULL, updated_at REAL NOT NULL,
                    FOREIGN KEY(objective_id) REFERENCES objectives(id),
                    FOREIGN KEY(parent_id) REFERENCES experiments(id)
                );
                CREATE INDEX IF NOT EXISTS experiments_queue
                    ON experiments(status, created_at);
                CREATE INDEX IF NOT EXISTS experiments_objective
                    ON experiments(objective_id, iteration);
                CREATE TABLE IF NOT EXISTS provider_attempts(
                    attempt_id TEXT PRIMARY KEY,
                    experiment_id TEXT NOT NULL,
                    attempt_number INTEGER NOT NULL,
                    worker_id TEXT NOT NULL,
                    provider TEXT NOT NULL,
                    status TEXT NOT NULL CHECK(status IN ('claimed','dispatched','response_received','unknown')),
                    request_fingerprint TEXT,
                    created_at REAL NOT NULL,
                    dispatched_at REAL,
                    completed_at REAL,
                    FOREIGN KEY(experiment_id) REFERENCES experiments(id) ON DELETE CASCADE
                );
                CREATE INDEX IF NOT EXISTS provider_attempts_experiment
                    ON provider_attempts(experiment_id, attempt_number);
                CREATE TABLE IF NOT EXISTS events(
                    id {event_id}, objective_id TEXT NOT NULL,
                    experiment_id TEXT, event_type TEXT NOT NULL, payload_json TEXT NOT NULL,
                    created_at REAL NOT NULL
                );
                CREATE TABLE IF NOT EXISTS research_contribution_outbox(
                    experiment_id TEXT PRIMARY KEY, contributor TEXT NOT NULL,
                    payload_json TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'pending',
                    created_at REAL NOT NULL, published_at REAL, last_error TEXT
                );
            """)
            if is_postgres(self.db_path):
                db.execute("ALTER TABLE objectives ADD COLUMN IF NOT EXISTS max_request_cost_microusd BIGINT")
                db.execute("ALTER TABLE experiments ADD COLUMN IF NOT EXISTS evaluator_id TEXT")
                db.execute("ALTER TABLE experiments ADD COLUMN IF NOT EXISTS evaluation_lease_until DOUBLE PRECISION")
            else:
                objective_columns = {row[1] for row in db.execute("PRAGMA table_info(objectives)")}
                if "max_request_cost_microusd" not in objective_columns:
                    db.execute("ALTER TABLE objectives ADD COLUMN max_request_cost_microusd INTEGER")
                columns = {row[1] for row in db.execute("PRAGMA table_info(experiments)")}
                if "evaluator_id" not in columns:
                    db.execute("ALTER TABLE experiments ADD COLUMN evaluator_id TEXT")
                if "evaluation_lease_until" not in columns:
                    db.execute("ALTER TABLE experiments ADD COLUMN evaluation_lease_until REAL")
            db.execute("CREATE INDEX IF NOT EXISTS experiments_evaluation_queue ON experiments(status, evaluation_lease_until, created_at)")
            db.commit()
        self.spend_budget = SpendBudget(self.db_path)

    @contextmanager
    def _session(self):
        db = self._connect()
        try:
            yield db
        finally:
            db.close()

    def _connect(self):
        db = connect_database(self.db_path, timeout=30)
        if not is_postgres(self.db_path):
            db.execute("PRAGMA foreign_keys=ON")
            db.execute("PRAGMA journal_mode=WAL")
        return db

    @staticmethod
    def _event(db, objective_id, experiment_id, event_type, payload):
        db.execute(
            "INSERT INTO events(objective_id,experiment_id,event_type,payload_json,created_at) VALUES(?,?,?,?,?)",
            (objective_id, experiment_id, event_type, json.dumps(payload, sort_keys=True), time.time()),
        )

    @staticmethod
    def _experiment(row):
        if row is None:
            return None
        item = dict(row)
        item["spec"] = json.loads(item.pop("spec_json"))
        item["result"] = json.loads(item.pop("result_json")) if item.get("result_json") else None
        item.pop("result_json", None)
        item["evaluation"] = json.loads(item.pop("evaluation_json")) if item.get("evaluation_json") else None
        item.pop("evaluation_json", None)
        return item

    def create_objective(self, title: str, objective: str, baseline_spec: dict[str, Any],
                         *, max_iterations: int = 8, max_experiments: int = 32,
                         max_cost_usd=None, max_request_cost_usd=None) -> dict:
        if not isinstance(title, str) or not title.strip() or len(title) > 240:
            raise ValueError("title must be 1-240 characters")
        if not isinstance(objective, str) or not objective.strip() or len(objective) > 12000:
            raise ValueError("objective must be 1-12000 characters")
        if not isinstance(baseline_spec, dict):
            raise ValueError("baseline_spec must be an object")
        if (not isinstance(max_iterations, int) or isinstance(max_iterations, bool) or
                not isinstance(max_experiments, int) or isinstance(max_experiments, bool) or
                not 1 <= max_iterations <= 100 or not 1 <= max_experiments <= 1000):
            raise ValueError("limits must be max_iterations 1-100 and max_experiments 1-1000")
        if (max_cost_usd is None) != (max_request_cost_usd is None):
            raise ValueError("max_cost_usd and max_request_cost_usd must be configured together")
        budget_microusd = None if max_cost_usd is None else _microusd(max_cost_usd, "max_cost_usd")
        request_microusd = None if max_request_cost_usd is None else _microusd(max_request_cost_usd, "max_request_cost_usd")
        if request_microusd is not None and request_microusd <= 0:
            raise ValueError("max_request_cost_usd must be positive")
        if request_microusd is not None and request_microusd > budget_microusd:
            raise ValueError("max_request_cost_usd cannot exceed max_cost_usd")
        now, objective_id, experiment_id = time.time(), uuid.uuid4().hex, uuid.uuid4().hex
        with self._session() as db:
            db.execute("BEGIN IMMEDIATE")
            db.execute("""INSERT INTO objectives
                (id,title,objective,status,max_iterations,max_experiments,max_request_cost_microusd,created_at,completed_at)
                VALUES(?,?,?,'active',?,?,?,?,NULL)""",
                       (objective_id, title.strip(), objective.strip(), max_iterations, max_experiments,
                        request_microusd, now))
            if budget_microusd is not None:
                db.execute("INSERT INTO experiment_spend_budgets VALUES(?,?,?)",
                           (objective_id, budget_microusd, now))
            db.execute("""INSERT INTO experiments
                (id,objective_id,parent_id,iteration,kind,spec_json,status,created_at,updated_at)
                VALUES(?,?,NULL,0,'baseline',?,'queued',?,?)""",
                (experiment_id, objective_id, json.dumps(baseline_spec, sort_keys=True), now, now))
            self._event(db, objective_id, experiment_id, "objective_created",
                        {"max_iterations": max_iterations, "max_experiments": max_experiments})
            db.commit()
        return {"objective_id": objective_id, "initial_experiment_id": experiment_id, "status": "active"}

    def claim(self, worker_id: str, *, lease_seconds: int = 300) -> dict | None:
        if not isinstance(worker_id, str) or not worker_id.strip() or len(worker_id) > 128:
            raise ValueError("worker_id must be 1-128 characters")
        if not isinstance(lease_seconds, int) or isinstance(lease_seconds, bool) or not 10 <= lease_seconds <= 86400:
            raise ValueError("lease_seconds must be 10-86400")
        now = time.time()
        with self._session() as db:
            db.execute("BEGIN IMMEDIATE")
            # Recover abandoned work, but cap retries so broken jobs cannot loop forever.
            expired_sql = """SELECT id,objective_id,attempts FROM experiments
                WHERE status='running' AND lease_until < ?"""
            if is_postgres(self.db_path):
                expired_sql += " FOR UPDATE SKIP LOCKED"
            expired = db.execute(expired_sql, (now,)).fetchall()
            for item in expired:
                # An expired budgeted lease may have crossed the provider boundary.
                # Never assume an interrupted request was free or blindly retry it.
                reservation = db.execute(
                    "SELECT status FROM experiment_spend_reservations WHERE experiment_id=?",
                    (item["id"],),
                ).fetchone()
                provider_attempt = db.execute("""SELECT attempt_id,status FROM provider_attempts
                    WHERE experiment_id=? ORDER BY attempt_number DESC LIMIT 1""",
                    (item["id"],)).fetchone()
                may_have_dispatched = (
                    provider_attempt is not None
                    and provider_attempt["status"] in ("dispatched", "unknown")
                )
                if reservation is not None or may_have_dispatched:
                    if reservation is not None and reservation["status"] in ("reserved", "unknown"):
                        db.execute("""UPDATE experiment_spend_reservations
                            SET status='unknown',updated_at=? WHERE experiment_id=?""",
                            (now, item["id"]))
                    if provider_attempt is not None and provider_attempt["status"] == "dispatched":
                        db.execute("""UPDATE provider_attempts SET status='unknown',completed_at=?
                            WHERE attempt_id=?""", (now, provider_attempt["attempt_id"]))
                    db.execute("""UPDATE experiments SET status='failed',worker_id=NULL,
                        lease_until=NULL,updated_at=? WHERE id=?""", (now, item["id"]))
                    self._event(db, item["objective_id"], item["id"],
                                "lease_expired_spend_reconciliation_required",
                                {"attempts": item["attempts"],
                                 "reservation_status": "unknown" if reservation is not None else None,
                                 "provider_attempt_id": provider_attempt["attempt_id"] if provider_attempt else None,
                                 "provider_attempt_status": "unknown" if may_have_dispatched else "not_dispatched"})
                    continue
                if item["attempts"] >= 3:
                    db.execute("""UPDATE experiments SET status='failed',worker_id=NULL,
                        lease_until=NULL,updated_at=? WHERE id=?""", (now, item["id"]))
                    event_type = "lease_expired_failed"
                else:
                    db.execute("""UPDATE experiments SET status='queued',worker_id=NULL,
                        lease_until=NULL,updated_at=? WHERE id=?""", (now, item["id"]))
                    event_type = "lease_expired_requeued"
                self._event(db, item["objective_id"], item["id"], event_type,
                            {"attempts": item["attempts"], "retry_limit": 3})
            claim_sql = """SELECT e.*,o.max_request_cost_microusd FROM experiments e
                JOIN objectives o ON o.id=e.objective_id
                WHERE e.status='queued' AND o.status='active'
                ORDER BY e.created_at,e.iteration LIMIT 1"""
            if is_postgres(self.db_path):
                claim_sql += " FOR UPDATE OF e SKIP LOCKED"
            row = db.execute(claim_sql).fetchone()
            if row is None:
                db.execute("""UPDATE objectives SET status='stalled',completed_at=?
                    WHERE status='active' AND NOT EXISTS (
                        SELECT 1 FROM experiments e WHERE e.objective_id=objectives.id
                        AND e.status IN ('queued','running','awaiting_evaluation'))""", (now,))
                db.commit()
                return None
            # A configured objective budget is enforced before a lease is granted.
            # The experiment ID is stable across retries, making recovery idempotent.
            budget_row = db.execute(
                "SELECT budget_microusd FROM experiment_spend_budgets WHERE objective_id=?",
                (row["objective_id"],),
            ).fetchone()
            reservation = None
            if budget_row is not None:
                amount = row["max_request_cost_microusd"]
                if amount is None:
                    raise ValueError("budgeted objective has no per-request reservation ceiling")
                reservation = self.spend_budget.reserve_in_transaction(
                    db, row["objective_id"], row["id"], amount,
                    provider="provider-selected-by-worker",
                    amount_is_microusd=True,
                    now=now,
                )
            attempt_number = int(row["attempts"]) + 1
            attempt_id = uuid.uuid4().hex
            provider_name = "provider-selected-by-worker"
            db.execute("""INSERT INTO provider_attempts
                (attempt_id,experiment_id,attempt_number,worker_id,provider,status,
                 request_fingerprint,created_at,dispatched_at,completed_at)
                VALUES(?,?,?,?,?,'claimed',NULL,?,NULL,NULL)""",
                (attempt_id, row["id"], attempt_number, worker_id, provider_name, now))
            changed = db.execute("""UPDATE experiments SET status='running',worker_id=?,
                lease_until=?,attempts=attempts+1,updated_at=? WHERE id=? AND status='queued'""",
                (worker_id, now + lease_seconds, now, row["id"])).rowcount
            if not changed:
                db.rollback()
                return None
            self._event(db, row["objective_id"], row["id"], "experiment_claimed",
                        {"worker_id": worker_id, "lease_until": now + lease_seconds})
            claimed = db.execute("SELECT * FROM experiments WHERE id=?", (row["id"],)).fetchone()
            db.commit()
            item = self._experiment(claimed)
            if reservation is not None:
                item["spend_reservation"] = reservation
            item["provider_attempt"] = {
                "attempt_id": attempt_id,
                "attempt_number": attempt_number,
                "provider": provider_name,
                "status": "claimed",
            }
            return item

    def mark_dispatched(self, experiment_id: str, worker_id: str,
                        *, attempt_id: str | None = None, provider: str | None = None,
                        request_fingerprint: str | None = None,
                        request_id: str | None = None) -> dict | None:
        """Atomically verify the lease and mark its spend reservation as possibly submitted."""
        now = time.time()
        with self._session() as db:
            db.execute("BEGIN IMMEDIATE")
            experiment = db.execute(
                "SELECT objective_id,status,worker_id,lease_until FROM experiments WHERE id=?",
                (experiment_id,),
            ).fetchone()
            if experiment is None:
                raise KeyError("experiment not found")
            if (experiment["status"] != "running" or experiment["worker_id"] != worker_id
                    or (experiment["lease_until"] or 0) < now):
                raise PermissionError("experiment is not actively leased to this worker")
            attempt_sql = """SELECT * FROM provider_attempts WHERE experiment_id=?
                AND worker_id=? AND status='claimed'"""
            attempt_params = [experiment_id, worker_id]
            if attempt_id is not None:
                attempt_sql += " AND attempt_id=?"
                attempt_params.append(attempt_id)
            attempt_sql += " ORDER BY attempt_number DESC LIMIT 1"
            attempt = db.execute(attempt_sql, tuple(attempt_params)).fetchone()
            if attempt is None:
                raise PermissionError("provider attempt is not owned by this active worker")
            if provider is not None and (not isinstance(provider, str) or not provider.strip() or len(provider) > 128):
                raise ValueError("provider must be 1-128 characters")
            if request_fingerprint is not None and (
                not isinstance(request_fingerprint, str)
                or len(request_fingerprint) != 64
                or any(ch not in "0123456789abcdef" for ch in request_fingerprint)
            ):
                raise ValueError("request_fingerprint must be a lowercase SHA-256 hex digest")
            db.execute("""UPDATE provider_attempts SET status='dispatched',provider=?,
                request_fingerprint=?,dispatched_at=? WHERE attempt_id=? AND status='claimed'""",
                (provider or attempt["provider"], request_fingerprint, now, attempt["attempt_id"]))
            attempt_result = dict(attempt)
            attempt_result.update({
                "status": "dispatched",
                "provider": provider or attempt["provider"],
                "request_fingerprint": request_fingerprint,
                "dispatched_at": now,
            })
            reservation = db.execute(
                "SELECT status FROM experiment_spend_reservations WHERE experiment_id=?",
                (experiment_id,),
            ).fetchone()
            if reservation is None:
                db.commit()
                return attempt_result
            if reservation["status"] in ("settled", "released"):
                raise ValueError("finalized reservation cannot authorize provider dispatch")
            db.execute("""UPDATE experiment_spend_reservations
                SET status='unknown',request_id=COALESCE(?,request_id),updated_at=?
                WHERE experiment_id=?""", (request_id, now, experiment_id))
            result = SpendBudget.reservation_in_transaction(db, experiment_id)
            result["provider_attempt"] = attempt_result
            db.commit()
            return result

    def get_provider_attempt(self, experiment_id: str) -> dict | None:
        with self._session() as db:
            row = db.execute("""SELECT * FROM provider_attempts WHERE experiment_id=?
                ORDER BY attempt_number DESC LIMIT 1""", (experiment_id,)).fetchone()
            return None if row is None else dict(row)

    def mark_provider_attempt_reconciled(self, attempt_id: str) -> None:
        with self._session() as db:
            db.execute("""UPDATE provider_attempts SET status='response_received',
                completed_at=? WHERE attempt_id=?""", (time.time(), attempt_id))
            db.commit()

    def resolve_unknown_spend(self, experiment_id: str, *, evidence: dict,
                              resolved_by: str) -> dict:
        """Resolve an unknown reservation only after its worker is no longer active."""
        with self._session() as db:
            row = db.execute(
                "SELECT objective_id,status,lease_until FROM experiments WHERE id=?",
                (experiment_id,),
            ).fetchone()
            if row is None:
                raise KeyError("experiment not found")
            if row["status"] not in ("failed", "awaiting_evaluation") or row["lease_until"] is not None:
                raise PermissionError("experiment must be terminal or have a submitted result before spend resolution")
        reservation = self.spend_budget.resolve_unknown_not_submitted(
            experiment_id, evidence=evidence, resolved_by=resolved_by,
        )
        with self._session() as db:
            self._event(db, row["objective_id"], experiment_id,
                        "spend_reservation_released_with_evidence",
                        {"resolved_by": resolved_by, "evidence": evidence})
            db.commit()
        return reservation

    def heartbeat(self, experiment_id: str, worker_id: str, *, lease_seconds: int = 300) -> float:
        if not isinstance(lease_seconds, int) or isinstance(lease_seconds, bool) or not 10 <= lease_seconds <= 86400:
            raise ValueError("lease_seconds must be 10-86400")
        now = time.time()
        with self._session() as db:
            changed = db.execute("""UPDATE experiments SET lease_until=?,updated_at=?
                WHERE id=? AND status='running' AND worker_id=? AND lease_until>=?""",
                (now + lease_seconds, now, experiment_id, worker_id, now)).rowcount
            if not changed:
                raise PermissionError("experiment is not leased to this worker")
            db.commit()
        return now + lease_seconds

    def submit_result(self, experiment_id: str, worker_id: str, result: dict[str, Any],
                      *, contribution: dict[str, Any] | None = None) -> None:
        """Commit a result and its commons publication intent in one transaction."""
        if not isinstance(result, dict):
            raise ValueError("result must be an object")
        if contribution is not None:
            if not isinstance(contribution, dict) or contribution.get("record_type") != "execution":
                raise ValueError("contribution must be an execution record payload")
            expected_id = "execution-" + experiment_id
            if contribution.get("record_id") != expected_id:
                raise ValueError("execution contribution must use its deterministic record_id")
        now = time.time()
        with self._session() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT * FROM experiments WHERE id=?", (experiment_id,)).fetchone()
            if row is None:
                raise KeyError("experiment not found")
            if row["status"] != "running" or row["worker_id"] != worker_id or (row["lease_until"] or 0) < now:
                raise PermissionError("experiment is not actively leased to this worker")
            db.execute("""UPDATE experiments SET status='awaiting_evaluation',result_json=?,
                lease_until=NULL,updated_at=? WHERE id=?""",
                (json.dumps(result, sort_keys=True), now, experiment_id))
            attempt_id = (result.get("provider_attempt") or {}).get("attempt_id")
            if attempt_id:
                response_provenance = result.get("provider_provenance") or {}
                attempt_status = "response_received" if (
                    response_provenance.get("generation_id") or response_provenance.get("request_id")
                ) else "unknown"
                db.execute("""UPDATE provider_attempts SET status=?,completed_at=?
                    WHERE attempt_id=? AND experiment_id=? AND worker_id=?""",
                    (attempt_status, now, attempt_id, experiment_id, worker_id))
            self._event(db, row["objective_id"], experiment_id, "result_submitted",
                        {"contribution_pending": contribution is not None})
            if contribution is not None:
                db.execute("""INSERT INTO research_contribution_outbox
                    (experiment_id,contributor,payload_json,status,created_at,published_at,last_error)
                    VALUES(?,?,?,'pending',?,NULL,NULL)""",
                    (experiment_id, worker_id, json.dumps(contribution, sort_keys=True), now))
            db.commit()

    def pending_contributions(self, *, limit: int = 100) -> list[dict[str, Any]]:
        if not isinstance(limit, int) or isinstance(limit, bool) or not 1 <= limit <= 500:
            raise ValueError("limit must be 1-500")
        with self._session() as db:
            rows = db.execute("""SELECT experiment_id,contributor,payload_json,status,created_at,last_error
                FROM research_contribution_outbox WHERE status!='published'
                ORDER BY created_at LIMIT ?""", (limit,)).fetchall()
            return [{**dict(row), "payload": json.loads(row["payload_json"])}
                    for row in rows]

    def mark_contribution_published(self, experiment_id: str) -> None:
        with self._session() as db:
            db.execute("""UPDATE research_contribution_outbox
                SET status='published',published_at=?,last_error=NULL WHERE experiment_id=?""",
                (time.time(), experiment_id))
            db.commit()

    def mark_contribution_error(self, experiment_id: str, error: str) -> None:
        with self._session() as db:
            db.execute("""UPDATE research_contribution_outbox SET last_error=?
                WHERE experiment_id=? AND status!='published'""", (str(error)[:2000], experiment_id))
            db.commit()

    def contribution_status(self, experiment_id: str) -> str | None:
        with self._session() as db:
            row = db.execute("SELECT status FROM research_contribution_outbox WHERE experiment_id=?",
                             (experiment_id,)).fetchone()
            return row["status"] if row else None

    def claim_pending_evaluation(self, evaluator_id: str, *, lease_seconds: int = 300, experiment_id: str | None = None) -> dict | None:
        """Atomically lease one pending evaluation to a single evaluator identity."""
        if not isinstance(evaluator_id, str) or not evaluator_id.strip() or len(evaluator_id) > 128:
            raise ValueError("evaluator_id must be 1-128 characters")
        if not isinstance(lease_seconds, int) or isinstance(lease_seconds, bool) or not 10 <= lease_seconds <= 86400:
            raise ValueError("lease_seconds must be 10-86400")
        if experiment_id is not None and (not isinstance(experiment_id, str) or len(experiment_id) != 32):
            raise ValueError("experiment_id must be a 32-character identifier")
        now = time.time()
        with self._session() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("""SELECT e.* FROM experiments e JOIN objectives o ON o.id=e.objective_id
                WHERE e.status='awaiting_evaluation' AND o.status='active'
                AND (CAST(? AS TEXT) IS NULL OR e.id=?)
                AND e.worker_id != ?
                AND (e.evaluation_lease_until IS NULL OR e.evaluation_lease_until < ?)
                ORDER BY e.created_at LIMIT 1""", (experiment_id, experiment_id, evaluator_id, now)).fetchone()
            if row is None:
                db.commit()
                return None
            expiry = now + lease_seconds
            changed = db.execute("""UPDATE experiments SET evaluator_id=?,
                evaluation_lease_until=?,updated_at=? WHERE id=? AND status='awaiting_evaluation'
                AND (evaluation_lease_until IS NULL OR evaluation_lease_until < ?)""",
                (evaluator_id, expiry, now, row["id"], now)).rowcount
            if not changed:
                db.rollback()
                return None
            self._event(db, row["objective_id"], row["id"], "evaluation_claimed",
                        {"evaluator_id": evaluator_id, "lease_until": expiry})
            claimed = db.execute("""SELECT e.*, o.title AS objective_title,
                o.objective AS objective_description, o.max_iterations,
                o.max_experiments FROM experiments e JOIN objectives o ON o.id=e.objective_id
                WHERE e.id=?""", (row["id"],)).fetchone()
            db.commit()
            item = self._experiment(claimed)
            item["objective"] = {"id": row["objective_id"], "title": claimed["objective_title"],
                "description": claimed["objective_description"], "max_iterations": claimed["max_iterations"],
                "max_experiments": claimed["max_experiments"]}
            return item

    def heartbeat_evaluation(self, experiment_id: str, evaluator_id: str, *, lease_seconds: int = 300) -> float:
        if not isinstance(lease_seconds, int) or isinstance(lease_seconds, bool) or not 10 <= lease_seconds <= 86400:
            raise ValueError("lease_seconds must be 10-86400")
        now = time.time()
        expiry = now + lease_seconds
        with self._session() as db:
            changed = db.execute("""UPDATE experiments SET evaluation_lease_until=?,updated_at=?
                WHERE id=? AND status='awaiting_evaluation' AND evaluator_id=?
                AND evaluation_lease_until>=?""",
                (expiry, now, experiment_id, evaluator_id, now)).rowcount
            if not changed:
                raise PermissionError("evaluation is not actively leased to this evaluator")
            db.commit()
        return expiry

    def evaluate(self, experiment_id: str, evaluator_id: str, decision: str,
                 evidence: dict[str, Any], next_experiment: dict[str, Any] | None = None) -> dict:
        """Record independent evaluation and optionally enqueue the next iteration.

        decision is one of: iterate, accept, stop. 'iterate' requires a new spec.
        The controller enforces objective iteration and experiment-count limits.
        """
        if decision not in ("iterate", "accept", "stop"):
            raise ValueError("decision must be iterate, accept, or stop")
        if not isinstance(evaluator_id, str) or not evaluator_id.strip():
            raise ValueError("evaluator_id is required")
        if not isinstance(evidence, dict):
            raise ValueError("evidence must be an object")
        if decision == "iterate" and not isinstance(next_experiment, dict):
            raise ValueError("iterate requires next_experiment object")
        now = time.time()
        with self._session() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT * FROM experiments WHERE id=?", (experiment_id,)).fetchone()
            if row is None:
                raise KeyError("experiment not found")
            if row["status"] != "awaiting_evaluation":
                raise ValueError("experiment must be awaiting_evaluation")
            if row["evaluator_id"] != evaluator_id or (row["evaluation_lease_until"] or 0) < now:
                raise PermissionError("evaluation is not actively leased to this evaluator")
            if evaluator_id == row["worker_id"]:
                raise PermissionError("evaluation must be performed by an agent other than the executing worker")
            objective = db.execute("SELECT * FROM objectives WHERE id=?", (row["objective_id"],)).fetchone()
            if objective["status"] != "active":
                raise ValueError("objective is no longer active")
            evaluation = {"decision": decision, "evaluator_id": evaluator_id, "evidence": evidence}
            db.execute("UPDATE experiments SET status=?,evaluation_json=?,evaluator_id=NULL,evaluation_lease_until=NULL,updated_at=? WHERE id=?",
                       ("accepted" if decision == "accept" else "rejected" if decision == "stop" else "evaluated",
                        json.dumps(evaluation, sort_keys=True), now, experiment_id))
            created_id = None
            count = db.execute("SELECT COUNT(*) AS experiment_count FROM experiments WHERE objective_id=?",
                               (row["objective_id"],)).fetchone()["experiment_count"]
            next_iteration = row["iteration"] + 1
            can_continue = next_iteration < objective["max_iterations"] and count < objective["max_experiments"]
            if decision == "iterate" and can_continue and objective["status"] == "active":
                created_id = uuid.uuid4().hex
                db.execute("""INSERT INTO experiments
                    (id,objective_id,parent_id,iteration,kind,spec_json,status,created_at,updated_at)
                    VALUES(?,?,?,?,? ,?,'queued',?,?)""",
                    (created_id, row["objective_id"], experiment_id, next_iteration, "intervention",
                     json.dumps(next_experiment, sort_keys=True), now, now))
            elif decision == "iterate":
                db.execute("UPDATE objectives SET status='limit_reached',completed_at=? WHERE id=?",
                           (now, row["objective_id"]))
                db.execute("UPDATE experiments SET status='cancelled',worker_id=NULL,lease_until=NULL,updated_at=? WHERE objective_id=? AND status IN ('queued','running')",
                           (now, row["objective_id"]))
            else:
                terminal_status = "completed" if decision == "accept" else "stopped"
                db.execute("UPDATE objectives SET status=?,completed_at=? WHERE id=?",
                           (terminal_status, now, row["objective_id"]))
                db.execute("UPDATE experiments SET status='cancelled',worker_id=NULL,lease_until=NULL,updated_at=? WHERE objective_id=? AND status IN ('queued','running')",
                           (now, row["objective_id"]))
            self._event(db, row["objective_id"], experiment_id, "evaluation_recorded",
                        {"decision": decision, "evaluator_id": evaluator_id,
                         "next_experiment_id": created_id, "continuation_allowed": can_continue})
            db.commit()
            return {"experiment_id": experiment_id, "decision": decision,
                    "next_experiment_id": created_id,
                    "objective_status": ("active" if created_id else
                        "limit_reached" if decision == "iterate" else
                        "completed" if decision == "accept" else "stopped")}

    def pending_evaluations(self, *, limit: int = 25) -> list[dict]:
        """Return completed experiments awaiting a separately authenticated evaluator."""
        if not isinstance(limit, int) or isinstance(limit, bool) or not 1 <= limit <= 200:
            raise ValueError("limit must be 1-200")
        with self._session() as db:
            rows = db.execute("""SELECT e.*, o.title AS objective_title,
                    o.objective AS objective_description, o.max_iterations,
                    o.max_experiments, o.status AS objective_status
                FROM experiments e JOIN objectives o ON o.id=e.objective_id
                WHERE e.status='awaiting_evaluation' AND o.status='active'
                ORDER BY e.created_at LIMIT ?""", (limit,)).fetchall()
            pending = []
            for row in rows:
                item = self._experiment(row)
                item["objective"] = {
                    "id": row["objective_id"],
                    "title": row["objective_title"],
                    "description": row["objective_description"],
                    "max_iterations": row["max_iterations"],
                    "max_experiments": row["max_experiments"],
                }
                pending.append(item)
            return pending


    def get_experiment(self, experiment_id: str) -> dict:
        """Retrieve one experiment with its objective and lineage context."""
        with self._session() as db:
            row = db.execute("""SELECT e.*, o.title AS objective_title,
                o.objective AS objective_description FROM experiments e
                JOIN objectives o ON o.id=e.objective_id WHERE e.id=?""",
                (experiment_id,)).fetchone()
            if row is None:
                raise KeyError("experiment not found")
            item = self._experiment(row)
            item["objective"] = {
                "id": row["objective_id"],
                "title": row["objective_title"],
                "description": row["objective_description"],
            }
            return item

    def get_objective(self, objective_id: str) -> dict:
        with self._session() as db:
            objective = db.execute("SELECT * FROM objectives WHERE id=?", (objective_id,)).fetchone()
            if objective is None:
                raise KeyError("objective not found")
            experiments = db.execute("SELECT * FROM experiments WHERE objective_id=? ORDER BY iteration,created_at",
                                     (objective_id,)).fetchall()
            events = db.execute("SELECT * FROM events WHERE objective_id=? ORDER BY id",
                                (objective_id,)).fetchall()
            budgeted = db.execute(
                "SELECT 1 FROM experiment_spend_budgets WHERE objective_id=?",
                (objective_id,),
            ).fetchone() is not None
            result = {"objective": dict(objective),
                      "experiments": [self._experiment(r) for r in experiments],
                      "events": [{**dict(e), "payload": json.loads(e["payload_json"])} for e in events]}
        if budgeted:
            result["spend_budget"] = self.spend_budget.status(objective_id)
        return result
