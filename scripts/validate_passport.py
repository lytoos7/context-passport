#!/usr/bin/env python3
"""Basic, dependency-free validator for Context Passport files.

Handles three inputs, detected from the file contents and extension:
- a JSON project state (PROJECT-STATE.json), checked against
  schemas/project-state.schema.json;
- a JSON project registry (PROJECT-REGISTRY.json), checked against
  schemas/project-registry.schema.json;
- a Markdown passport (PROJECT-PASSPORT.md), checked for its required
  sections and likely secrets.

Keep the JSON checks in sync with the schema files.
"""
import argparse
import json
import re
import sys
from pathlib import Path

TASK_STATES = {"TODO", "IN_PROGRESS", "BLOCKED", "DONE", "UNVERIFIED", "CANCELLED"}
DECISION_STATES = {"CONFIRMED", "PROPOSED", "SUPERSEDED", "REJECTED"}
PROJECT_STATES = {"NOT_STARTED", "IN_PROGRESS", "BLOCKED", "DONE", "UNVERIFIED"}
VERIFICATION_STATES = {"VERIFIED", "UNVERIFIED"}
FRESHNESS_STATES = {"CURRENT", "NEEDS_RECHECK", "STALE"}
RISK_TYPES = {"ASSUMPTION", "OPEN", "RISK"}
PASSPORT_SECTIONS = [
    "Identity", "Current snapshot", "Success criteria", "Hard constraints",
    "Decision ledger", "Evidence ledger", "Task board", "Privacy review",
]

SECRET_PATTERNS = [
    ("private key block", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----", re.I)),
    ("common API key", re.compile(r"\b(?:sk-[A-Za-z0-9_-]{16,}|AIza[0-9A-Za-z_-]{30,})\b")),
    ("token assignment", re.compile(r"(?i)\b(?:api[_-]?key|access[_-]?token|client[_-]?secret)\s*[:=]\s*['\"]?[A-Za-z0-9._~+/=-]{12,}")),
    ("password assignment", re.compile(r"(?i)\bpassword\s*[:=]\s*['\"]?\S{8,}")),
]


def check_collection(data, collection, state_key, allowed, required_fields, errors):
    """Validate one ledger collection; return the set of its IDs."""
    items = data.get(collection, [])
    if not isinstance(items, list):
        errors.append(f"{collection} must be an array")
        return set()
    ids = []
    for index, item in enumerate(items):
        if not isinstance(item, dict):
            errors.append(f"{collection}[{index}] must be an object")
            continue
        for field in required_fields:
            if not item.get(field):
                errors.append(f"{collection}[{index}] is missing required field: {field}")
        item_id = item.get("id")
        if item_id:
            ids.append(item_id)
        if item.get(state_key) not in allowed:
            errors.append(f"{collection}[{index}] has invalid {state_key}: {item.get(state_key)}")
    duplicates = sorted({x for x in ids if ids.count(x) > 1})
    if duplicates:
        errors.append(f"Duplicate IDs in {collection}: {', '.join(duplicates)}")
    return set(ids)


def report(errors, warnings):
    for warning in warnings:
        print(f"WARNING: {warning}")
    for error in errors:
        print(f"ERROR: {error}")
    if errors:
        print(f"\nFAILED: {len(errors)} error(s), {len(warnings)} warning(s)")
        return 1
    print(f"PASSED: basic structure valid; {len(warnings)} warning(s)")
    print("Note: heuristic checks cannot guarantee that the file is free of sensitive information.")
    return 0


def validate_registry(data):
    errors, warnings = [], []
    if not data.get("registry_version"):
        errors.append("Missing required top-level field: registry_version")
    projects = data.get("projects", [])
    if not isinstance(projects, list):
        errors.append("projects must be an array")
        return errors, warnings
    ids = []
    for index, entry in enumerate(projects):
        if not isinstance(entry, dict):
            errors.append(f"projects[{index}] must be an object")
            continue
        for field in ["project_id", "name", "passport_path", "status", "next_action"]:
            if not entry.get(field):
                errors.append(f"projects[{index}] is missing required field: {field}")
        if entry.get("status") not in PROJECT_STATES:
            errors.append(f"projects[{index}] has invalid status: {entry.get('status')}")
        if entry.get("project_id"):
            ids.append(entry["project_id"])
    duplicates = sorted({x for x in ids if ids.count(x) > 1})
    if duplicates:
        errors.append(f"Duplicate project IDs in registry: {', '.join(duplicates)}")
    return errors, warnings


def validate_markdown(raw):
    errors, warnings = [], []
    lowered = raw.lower()
    for section in PASSPORT_SECTIONS:
        if section.lower() not in lowered:
            errors.append(f"Missing required passport section: {section}")
    for label, pattern in SECRET_PATTERNS:
        if pattern.search(raw):
            warnings.append(f"Possible {label} detected. Inspect and redact before sharing.")
    return errors, warnings


def validate_state(data, raw):
    errors, warnings = [], []
    required = ["schema_version", "project", "decisions", "evidence", "tasks", "privacy"]
    for key in required:
        if key not in data:
            errors.append(f"Missing required top-level field: {key}")

    project = data.get("project", {})
    if not isinstance(project, dict):
        errors.append("project must be an object")
        project = {}
    for key in ["project_id", "name", "goal", "status"]:
        if not project.get(key):
            errors.append(f"Missing project.{key}")
    if project.get("status") not in PROJECT_STATES:
        errors.append(f"Invalid project.status: {project.get('status')}")

    decision_ids = check_collection(
        data, "decisions", "status", DECISION_STATES,
        ["id", "claim", "status", "source"], errors,
    )
    check_collection(
        data, "tasks", "status", TASK_STATES,
        ["id", "title", "status", "next_step"], errors,
    )
    evidence_ids = check_collection(
        data, "evidence", "verification", VERIFICATION_STATES,
        ["id", "claim", "source", "verification"], errors,
    )

    for index, item in enumerate(data.get("evidence", [])):
        if isinstance(item, dict):
            freshness = item.get("freshness")
            if freshness is not None and freshness not in FRESHNESS_STATES:
                errors.append(f"evidence[{index}] has invalid freshness: {freshness}")

    for index, decision in enumerate(data.get("decisions", [])):
        if isinstance(decision, dict):
            supersedes = decision.get("supersedes")
            if supersedes and supersedes not in decision_ids:
                errors.append(
                    f"decisions[{index}] supersedes unknown decision id: {supersedes}"
                )

    evidence_by_id = {
        item["id"]: item
        for item in data.get("evidence", [])
        if isinstance(item, dict) and item.get("id")
    }
    for index, task in enumerate(data.get("tasks", [])):
        if not isinstance(task, dict):
            continue
        for ref in task.get("evidence_ids") or []:
            if ref not in evidence_ids:
                errors.append(f"tasks[{index}] references unknown evidence id: {ref}")
        if task.get("status") == "DONE" and not task.get("evidence_ids"):
            warnings.append(f"tasks[{index}] is DONE but has no evidence_ids; verify completion manually")
        if task.get("status") == "DONE":
            for ref in task.get("evidence_ids") or []:
                evidence = evidence_by_id.get(ref)
                if evidence is not None and evidence.get("verification") != "VERIFIED":
                    warnings.append(
                        f"tasks[{index}] is DONE but evidence {ref} is {evidence.get('verification')}; verify completion manually"
                    )

    for index, risk in enumerate(data.get("risks", [])):
        if not isinstance(risk, dict):
            errors.append(f"risks[{index}] must be an object")
            continue
        for field in ["id", "description", "type"]:
            if not risk.get(field):
                errors.append(f"risks[{index}] is missing required field: {field}")
        if risk.get("type") not in RISK_TYPES:
            errors.append(f"risks[{index}] has invalid type: {risk.get('type')}")

    for index, entry in enumerate(data.get("files", [])):
        if not isinstance(entry, dict):
            errors.append(f"files[{index}] must be an object")
        elif not entry.get("path"):
            errors.append(f"files[{index}] is missing required field: path")

    privacy = data.get("privacy", {})
    if not isinstance(privacy, dict) or "reviewed" not in privacy or "redactions" not in privacy:
        errors.append("privacy must contain reviewed and redactions")
    elif privacy.get("reviewed") is not True:
        warnings.append("Privacy review is not marked complete")

    for label, pattern in SECRET_PATTERNS:
        if pattern.search(raw):
            warnings.append(f"Possible {label} detected. Inspect and redact before sharing.")

    return errors, warnings


def main():
    parser = argparse.ArgumentParser(
        description="Validate a Context Passport state, registry, or Markdown passport file."
    )
    parser.add_argument("file", type=Path, help="Path to the passport file (.json or .md)")
    args = parser.parse_args()

    try:
        raw = args.file.read_text(encoding="utf-8")
    except FileNotFoundError:
        print(f"ERROR: file not found: {args.file}")
        return 2

    if args.file.suffix.lower() == ".md":
        errors, warnings = validate_markdown(raw)
        return report(errors, warnings)

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        print(f"ERROR: invalid JSON at line {exc.lineno}, column {exc.colno}: {exc.msg}")
        return 2

    if isinstance(data, dict) and "projects" in data and "project" not in data:
        errors, warnings = validate_registry(data)
    else:
        errors, warnings = validate_state(data, raw)
    return report(errors, warnings)


if __name__ == "__main__":
    sys.exit(main())
