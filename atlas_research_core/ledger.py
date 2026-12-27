"""Portable hash-linked research ledger utilities.

Hashes detect accidental changes and broken ordering; they do not authenticate
authors, establish truth, or prevent a privileged party from rewriting a ledger.
"""
import hashlib
import json
import os
from datetime import datetime

RECORD_TYPES = {
    "question", "hypothesis", "protocol", "execution", "observation",
    "analysis", "critique", "replication", "synthesis", "decision",
}
RELATION_TYPES = {
    "supports", "contradicts", "replicates", "fails_to_replicate",
    "extends", "depends_on", "uses_artifact", "uses_dataset",
    "evaluates", "supersedes", "revises",
}
REQUIRED = {
    "schema_version", "record_id", "record_type", "created_utc",
    "title", "summary", "content", "provenance", "limitations", "relations",
}


def canonical_json(value):
    return json.dumps(
        value, sort_keys=True, ensure_ascii=False,
        separators=(",", ":"), allow_nan=False,
    )


def validate_record(record, require_hash=False):
    if not isinstance(record, dict):
        raise ValueError("record must be a JSON object")
    missing = sorted(REQUIRED - set(record))
    if missing:
        raise ValueError("missing required fields: " + ", ".join(missing))
    if record["schema_version"] != "1.0":
        raise ValueError("schema_version must be '1.0'")
    if not isinstance(record["record_id"], str) or not record["record_id"].strip():
        raise ValueError("record_id must be a non-empty string")
    if record["record_type"] not in RECORD_TYPES:
        raise ValueError("unsupported record_type")
    if not isinstance(record["title"], str) or not record["title"].strip():
        raise ValueError("title must be a non-empty string")
    if not isinstance(record["summary"], str) or not record["summary"].strip():
        raise ValueError("summary must be a non-empty string")
    if not isinstance(record["content"], dict):
        raise ValueError("content must be a JSON object")
    if not isinstance(record["provenance"], dict):
        raise ValueError("provenance must be a JSON object")
    for key in ("contributor", "origin", "ai_assistance"):
        value = record["provenance"].get(key)
        if not isinstance(value, str) or not value.strip():
            raise ValueError("provenance." + key + " must be a non-empty string")
    hashes = record["provenance"].get("artifact_hashes")
    if not isinstance(hashes, list) or any(
        not isinstance(item, str) or len(item) != 64
        or any(ch not in "0123456789abcdefABCDEF" for ch in item)
        for item in hashes
    ):
        raise ValueError("provenance.artifact_hashes must be an array of SHA-256 hex digests")
    try:
        stamp = datetime.fromisoformat(record["created_utc"].replace("Z", "+00:00"))
        if stamp.tzinfo is None:
            raise ValueError
    except (AttributeError, TypeError, ValueError):
        raise ValueError("created_utc must be an offset-aware ISO-8601 timestamp")
    limitations = record["limitations"]
    if not isinstance(limitations, list) or not limitations or any(
        not isinstance(item, str) or not item.strip() for item in limitations
    ):
        raise ValueError("limitations must be a non-empty array of explicit statements")
    relations = record["relations"]
    if not isinstance(relations, list):
        raise ValueError("relations must be an array")
    for relation in relations:
        if not isinstance(relation, dict) or relation.get("relation") not in RELATION_TYPES:
            raise ValueError("each relation must use a supported relation type")
        if not isinstance(relation.get("target_record_id"), str) or not relation["target_record_id"].strip():
            raise ValueError("each relation needs a target_record_id")
    if require_hash:
        for key in ("previous_record_hash", "record_hash"):
            if key not in record:
                raise ValueError("missing " + key)
        previous = record["previous_record_hash"]
        if previous is not None and (
            not isinstance(previous, str) or len(previous) != 64
            or any(ch not in "0123456789abcdefABCDEF" for ch in previous)
        ):
            raise ValueError("previous_record_hash must be null or a SHA-256 hex digest")
        digest = record["record_hash"]
        if not isinstance(digest, str) or len(digest) != 64 or any(
            ch not in "0123456789abcdefABCDEF" for ch in digest
        ):
            raise ValueError("record_hash must be a SHA-256 hex digest")
    return True


def calculate_record_hash(record):
    payload = dict(record)
    payload.pop("record_hash", None)
    return hashlib.sha256(canonical_json(payload).encode("utf-8")).hexdigest()


def _read_records(path):
    records = []
    if not os.path.exists(path):
        return records
    with open(path, "r", encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, 1):
            if not line.strip():
                raise ValueError("blank line at ledger line " + str(line_number))
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise ValueError("invalid JSON at ledger line " + str(line_number)) from exc
    return records


def verify_ledger(path):
    records = _read_records(path)
    previous_hash = None
    seen_ids = set()
    for line_number, record in enumerate(records, 1):
        validate_record(record, require_hash=True)
        if record["record_id"] in seen_ids:
            raise ValueError("duplicate record_id at ledger line " + str(line_number))
        seen_ids.add(record["record_id"])
        if record["previous_record_hash"] != previous_hash:
            raise ValueError("broken previous_record_hash at ledger line " + str(line_number))
        expected = calculate_record_hash(record)
        if record["record_hash"] != expected:
            raise ValueError("record_hash mismatch at ledger line " + str(line_number))
        previous_hash = expected
    return {
        "valid": True,
        "records": len(records),
        "head_hash": previous_hash,
        "record_ids": sorted(seen_ids),
        "integrity_note": (
            "Hash-chain integrity verified. This does not authenticate authors, "
            "prove factual truth, or prevent complete ledger replacement."
        ),
    }


def append_record(path, record):
    """Validate and append one record, returning the sealed record."""
    existing = verify_ledger(path)
    current = _read_records(path)
    if record.get("record_id") in {item["record_id"] for item in current}:
        raise ValueError("record_id already exists in ledger")
    sealed = dict(record)
    sealed["previous_record_hash"] = existing["head_hash"]
    sealed.pop("record_hash", None)
    validate_record(sealed)
    sealed["record_hash"] = calculate_record_hash(sealed)
    line = canonical_json(sealed) + "\n"
    with open(path, "a", encoding="utf-8", newline="") as stream:
        stream.write(line)
        stream.flush()
        os.fsync(stream.fileno())
    return sealed
