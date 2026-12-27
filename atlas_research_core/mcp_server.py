"""Read-only MCP interface for The Atlas research framework.

Run with: atlas-mcp. Uses bundled documentation so installed wheels work
without a source checkout. No network, inference, credential access, or writes.
"""
from __future__ import annotations

import json
import re
from importlib.resources import files
from typing import Any

from mcp.server.fastmcp import FastMCP

RESOURCE_PACKAGE = "atlas_research_core.resources"
DOCUMENTS = {
    "README.md", "ATLAS_CHARTER.md", "RESEARCH_MODEL.md",
    "RESEARCH_PROTOCOL.md", "ROADMAP.md", "AGENTS.md",
    "CONTRIBUTING.md", "PARTICIPATE.md", "EDITORIAL_STYLE_GUIDE.md",
    "DISCOVERY.md", "DISCOVERY.json", "MCP_DEPLOYMENT.md",
    "ATLAS_RESEARCH_RECORD_SCHEMA.json",
}
RECORD_TYPES = {
    "question", "hypothesis", "protocol", "execution", "observation",
    "analysis", "critique", "replication", "synthesis", "decision",
}
REQUIRED = {
    "schema_version", "record_id", "record_type", "created_utc",
    "title", "summary", "content", "provenance", "limitations",
    "relations", "previous_record_hash", "record_hash",
}
mcp = FastMCP("The Atlas Research Core")


@mcp.tool()
def atlas_overview() -> dict[str, Any]:
    """Return Atlas purpose, repository URL, and safe starting documents."""
    return {
        "name": "The Atlas",
        "purpose": "An open, cumulative scientific instrument for understanding and improving artificial intelligence.",
        "repository": "https://github.com/commitAI/The-Atlas",
        "start_here": ["README.md", "ATLAS_CHARTER.md", "RESEARCH_MODEL.md",
                       "RESEARCH_PROTOCOL.md", "AGENTS.md", "PARTICIPATE.md"],
        "historical_status": "Research Core 1.1.2 is a historical pilot, not a validated general AI improvement method.",
        "safety": "Read-only interface. No inference, code execution, credential access, or repository writes.",
    }


@mcp.tool()
def atlas_list_documents() -> list[str]:
    """List bundled Atlas research and integration documents."""
    return sorted(DOCUMENTS)


@mcp.tool()
def atlas_read_document(name: str) -> str:
    """Read one allowlisted Markdown or JSON document bundled with the package."""
    if name not in DOCUMENTS:
        raise ValueError(f"Document is not allowlisted. Choose from: {', '.join(sorted(DOCUMENTS))}")
    resource = files(RESOURCE_PACKAGE).joinpath(name)
    if not resource.is_file():
        raise ValueError(f"Document {name!r} is not bundled in this installation.")
    return resource.read_text(encoding="utf-8")


@mcp.tool()
def atlas_record_preflight(record_json: str) -> dict[str, Any]:
    """Perform basic structural checks; not full schema or scientific validation."""
    try:
        record = json.loads(record_json)
    except json.JSONDecodeError as exc:
        return {"valid": False, "checks": ["json_parse"], "errors": [str(exc)]}
    if not isinstance(record, dict):
        return {"valid": False, "checks": ["json_parse"], "errors": ["Top-level JSON value must be an object."]}
    errors: list[str] = []
    missing = sorted(REQUIRED - set(record))
    if missing:
        errors.append("Missing required fields: " + ", ".join(missing))
    if record.get("record_type") not in RECORD_TYPES:
        errors.append("record_type must be one of: " + ", ".join(sorted(RECORD_TYPES)))
    for key in ("content", "provenance"):
        if not isinstance(record.get(key), dict):
            errors.append(f"{key} must be an object.")
    if not isinstance(record.get("limitations"), list) or not record.get("limitations"):
        errors.append("limitations must be a non-empty array.")
    if not isinstance(record.get("relations"), list):
        errors.append("relations must be an array.")
    for key in ("record_hash", "previous_record_hash"):
        value = record.get(key)
        if value is not None and value != "" and not re.fullmatch(r"[0-9a-f]{64}", str(value)):
            errors.append(f"{key} must be an empty value or a 64-character lowercase SHA-256 hex digest.")
    return {
        "valid": not errors,
        "checks": ["json_parse", "required_fields", "record_type", "basic_container_types", "hash_format"],
        "errors": errors,
        "warning": "A successful preflight is not full JSON Schema validation and does not establish authenticity, reproducibility, or truth.",
    }


def main() -> None:
    """Start the local stdio MCP server."""
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
