"""Model-agnostic structural analysis of explicit reasoning artifacts.

This module analyzes traceability and graph structure. It does not infer hidden
model cognition or certify semantic/logical validity.
"""
from __future__ import annotations

from collections import defaultdict, deque
from typing import Any


def _strings(value: Any, field: str) -> list[str]:
    if not isinstance(value, list) or any(not isinstance(x, str) or not x.strip() for x in value):
        raise ValueError(f"{field} must be an array of non-empty strings")
    return value


def analyze_reasoning(trace: dict[str, Any]) -> dict[str, Any]:
    """Validate a reasoning trace and report transparent structural diagnostics.

    Trace shape: sources, premises, steps, conclusion_id. Nodes may refer to
    source IDs and prerequisite node IDs. Contradictions are detected only
    when authors explicitly provide matching proposition_key values and
    opposite polarity values.
    """
    if not isinstance(trace, dict):
        raise ValueError("trace must be a JSON object")
    for key in ("sources", "premises", "steps"):
        if not isinstance(trace.get(key), list):
            raise ValueError(f"{key} must be an array")
    if not trace["steps"]:
        raise ValueError("steps must contain at least one inference step")

    sources: dict[str, dict] = {}
    nodes: dict[str, dict] = {}
    kinds: dict[str, str] = {}
    for kind in ("sources", "premises", "steps"):
        for item in trace[kind]:
            if not isinstance(item, dict):
                raise ValueError(f"each {kind[:-1]} must be an object")
            node_id = item.get("id")
            if not isinstance(node_id, str) or not node_id.strip():
                raise ValueError(f"each {kind[:-1]} needs a non-empty id")
            if node_id in nodes or node_id in sources:
                raise ValueError(f"duplicate id: {node_id}")
            if kind == "sources":
                sources[node_id] = item
            else:
                nodes[node_id] = item
                kinds[node_id] = kind[:-1]
    if not sources and any(item.get("source_refs") for item in nodes.values()):
        # References will be reported as unresolved below; empty source lists
        # are allowed for exploratory traces.
        pass

    dependencies: dict[str, list[str]] = {}
    unresolved_sources: list[dict[str, str]] = []
    dangling_dependencies: list[dict[str, str]] = []
    ungrounded_nodes: list[str] = []
    for node_id, item in nodes.items():
        refs = _strings(item.get("source_refs", []), f"{node_id}.source_refs")
        deps = _strings(item.get("depends_on", []), f"{node_id}.depends_on")
        dependencies[node_id] = deps
        for ref in refs:
            if ref not in sources:
                unresolved_sources.append({"node_id": node_id, "source_id": ref})
        for dep in deps:
            if dep not in nodes:
                dangling_dependencies.append({"node_id": node_id, "dependency_id": dep})
        if not refs and not deps:
            ungrounded_nodes.append(node_id)
        confidence = item.get("confidence")
        if confidence is not None and (
            isinstance(confidence, bool) or not isinstance(confidence, (int, float))
            or not 0 <= confidence <= 1
        ):
            raise ValueError(f"{node_id}.confidence must be between 0 and 1")

    # Detect directed cycles among declared inference dependencies.
    state: dict[str, int] = {}
    cycles: list[list[str]] = []
    stack: list[str] = []

    def visit(node_id: str) -> None:
        state[node_id] = 1
        stack.append(node_id)
        for dep in dependencies.get(node_id, []):
            if dep not in nodes:
                continue
            if state.get(dep, 0) == 0:
                visit(dep)
            elif state.get(dep) == 1:
                start = stack.index(dep)
                cycle = stack[start:] + [dep]
                if cycle not in cycles:
                    cycles.append(cycle)
        stack.pop()
        state[node_id] = 2

    for node_id in nodes:
        if state.get(node_id, 0) == 0:
            visit(node_id)

    conclusion_id = trace.get("conclusion_id")
    if not isinstance(conclusion_id, str) or conclusion_id not in nodes:
        raise ValueError("conclusion_id must identify a premise or inference step")

    # Walk backward from conclusion to identify the evidence actually used.
    reachable: set[str] = set()
    queue = deque([conclusion_id])
    while queue:
        current = queue.popleft()
        if current in reachable or current not in nodes:
            continue
        reachable.add(current)
        queue.extend(dep for dep in dependencies.get(current, []) if dep in nodes)
    disconnected = sorted(set(nodes) - reachable)

    # Contradiction checks require explicit proposition identity and polarity.
    propositions: dict[str, dict[str, list[str]]] = defaultdict(lambda: defaultdict(list))
    for node_id, item in nodes.items():
        key, polarity = item.get("proposition_key"), item.get("polarity")
        if isinstance(key, str) and key.strip() and polarity in ("affirmed", "denied"):
            propositions[key][polarity].append(node_id)
    contradictions = []
    for key, values in propositions.items():
        if values["affirmed"] and values["denied"]:
            contradictions.append({
                "proposition_key": key,
                "affirmed_by": sorted(values["affirmed"]),
                "denied_by": sorted(values["denied"]),
            })

    used_sources = {
        ref for node in reachable for ref in nodes[node].get("source_refs", [])
        if ref in sources
    }
    used_premises = {
        node for node in reachable if kinds[node] == "premise"
    }
    max_depth: dict[str, int] = {}

    def depth(node_id: str, visiting: set[str] | None = None) -> int:
        if node_id in max_depth:
            return max_depth[node_id]
        visiting = set() if visiting is None else visiting
        if node_id in visiting:
            return 0
        visiting.add(node_id)
        value = 1 + max(
            (depth(dep, visiting) for dep in dependencies.get(node_id, []) if dep in nodes),
            default=0,
        )
        visiting.remove(node_id)
        max_depth[node_id] = value
        return value

    graph_depth = depth(conclusion_id)
    step_count = sum(1 for kind in kinds.values() if kind == "step")
    metrics = {
        "source_count": len(sources),
        "premise_count": sum(1 for kind in kinds.values() if kind == "premise"),
        "step_count": step_count,
        "reachable_node_count": len(reachable),
        "disconnected_node_count": len(disconnected),
        "used_source_count": len(used_sources),
        "used_premise_count": len(used_premises),
        "source_coverage": len(used_sources) / len(sources) if sources else None,
        "premise_coverage": (
            len(used_premises) / sum(1 for kind in kinds.values() if kind == "premise")
            if any(kind == "premise" for kind in kinds.values()) else None
        ),
        "inference_depth": graph_depth,
    }
    issues = []
    if unresolved_sources:
        issues.append("unresolved_source_references")
    if dangling_dependencies:
        issues.append("dangling_dependencies")
    if cycles:
        issues.append("cyclic_dependencies")
    if ungrounded_nodes:
        issues.append("ungrounded_nodes")
    if disconnected:
        issues.append("steps_or_premises_not_used_by_conclusion")
    if contradictions:
        issues.append("explicit_proposition_conflicts")

    return {
        "trace_id": trace.get("trace_id"),
        "task_id": trace.get("task_id"),
        "model": trace.get("model", {}),
        "conclusion_id": conclusion_id,
        "metrics": metrics,
        "issues": issues,
        "diagnostics": {
            "unresolved_sources": unresolved_sources,
            "dangling_dependencies": dangling_dependencies,
            "cycles": cycles,
            "ungrounded_nodes": sorted(ungrounded_nodes),
            "disconnected_nodes": disconnected,
            "explicit_contradictions": contradictions,
        },
        "interpretation": (
            "Structural analysis only. This report checks declared references and graph "
            "properties; it does not establish that source material is true, that an "
            "inference is semantically valid, or that the trace faithfully represents "
            "a model's hidden internal reasoning."
        ),
    }


def compare_reasoning(left: dict[str, Any], right: dict[str, Any]) -> dict[str, Any]:
    """Compare structural diagnostics for two traces of the same task."""
    a, b = analyze_reasoning(left), analyze_reasoning(right)
    if a.get("task_id") != b.get("task_id"):
        raise ValueError("traces must share the same task_id for comparison")
    fields = (
        "source_coverage", "premise_coverage", "disconnected_node_count",
        "used_source_count", "inference_depth",
    )
    deltas = {}
    for field in fields:
        av, bv = a["metrics"][field], b["metrics"][field]
        deltas[field] = None if av is None or bv is None else bv - av
    return {
        "task_id": a.get("task_id"),
        "left": a,
        "right": b,
        "right_minus_left": deltas,
        "interpretation": (
            "Descriptive structural comparison, not a ranking of reasoning quality. "
            "A structurally cleaner trace can still contain invalid reasoning."
        ),
    }
