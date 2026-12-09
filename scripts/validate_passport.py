#!/usr/bin/env python3
"""Dependency-free validator for Context Passport files.

Handles three inputs, detected from the file contents and extension:
- a JSON project state (PROJECT-STATE.json), checked against
  schemas/project-state.schema.json;
- a JSON project registry (PROJECT-REGISTRY.json), checked against
  schemas/project-registry.schema.json;
- a Markdown passport (PROJECT-PASSPORT.md), checked for its required
  section headings and likely secrets. Markdown files that are not
  passports (for example HANDOFF.md) are skipped, not misvalidated.

Malformed input produces validation errors, never a traceback.
Detected secrets are errors: a file that appears to contain a secret
fails validation. The JSON checks are driven by the schema files in
schemas/ when they are present (additionalProperties, field types,
enums); without them, built-in fallback checks cover the same fields.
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
STRING_ARRAY_FIELDS = [
    "constraints", "preferences", "rejected_options",
    "success_criteria", "open_questions",
]
# (label shown in errors, text that must appear in a Markdown heading)
PASSPORT_SECTIONS = [
    ("Identity", "identity"),
    ("Current snapshot", "current snapshot"),
    ("Success criteria", "success criteria"),
    ("Hard constraints", "hard constraints"),
    ("Preferences", "preferences"),
    ("Rejected options", "rejected"),
    ("Decision ledger", "decision ledger"),
    ("Evidence ledger", "evidence ledger"),
    ("Task board", "task board"),
    ("Risks, assumptions, unknowns", "risks"),
    ("Files and environment", "files and environment"),
    ("Change history", "change history"),
    ("Receiving-AI instructions", "receiving-ai instructions"),
    ("Open questions", "open questions"),
    ("Privacy review", "privacy review"),
]
HEADING_RE = re.compile(r"^#{1,6}\s+(.*?)\s*$", re.MULTILINE)

SECRET_PATTERNS = [
    ("private key block", re.compile(r"-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----")),
    ("common API key", re.compile(r"\b(?:sk-[A-Za-z0-9_-]{16,}|AIza[0-9A-Za-z_-]{30,})\b")),
    ("Stripe-style secret key", re.compile(r"\b(?:sk|rk)_(?:live|test)_[A-Za-z0-9]{16,}\b")),
    ("GitHub token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b|\bgithub_pat_[A-Za-z0-9_]{20,}\b")),
    ("AWS access key id", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("Slack token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b")),
    ("JSON web token", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b")),
    ("Bearer token", re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._~+/=-]{16,}")),
    ("database URI with credentials", re.compile(r"[a-z][a-z0-9+.-]*://[^\s:/@]+:[^\s/@]{4,}@", re.I)),
    ("token assignment", re.compile(r"(?i)\b(?:api[_-]?key|access[_-]?token|client[_-]?secret|auth[_-]?token|secret[_-]?key)(?:\*\*)?`?\\?[\"']?\s*[:=]\s*(?:\*\*)?\s*(?!\\?[\"']?`?(?:(?:\[REDACTED\]|REDACTED\b)(?![A-Za-z0-9_])|\*{3,}|example\b|your[-_]))\\?[\"']?`?[A-Za-z0-9._~+/=-]{12,}")),
    ("password assignment", re.compile(r"(?i)\bpassword(?:\*\*)?`?\\?[\"']?\s*[:=]\s*(?:\*\*)?\s*(?!\\?[\"']?`?(?:(?:\[REDACTED\]|REDACTED\b)(?![A-Za-z0-9_])|\*{3,}|example\b|your[-_ ]|changeme\b|placeholder\b))\\?[\"']?`?\S{8,}")),
]


def scan_secrets(raw):
    """Return one error string per secret pattern found in the raw text."""
    return [
        f"Possible {label} detected. Remove it and replace it with [REDACTED] before sharing."
        for label, pattern in SECRET_PATTERNS
        if pattern.search(raw)
    ]


CONFIDENCE_STATES = {"HIGH", "MEDIUM", "LOW"}
SCHEMA_DIR = Path(__file__).resolve().parent.parent / "schemas"
_TYPE_CHECKS = {
    "string": lambda value: isinstance(value, str),
    "boolean": lambda value: isinstance(value, bool),
    "null": lambda value: value is None,
    "array": lambda value: isinstance(value, list),
    "object": lambda value: isinstance(value, dict),
}
_TYPE_PHRASES = {
    "string": "a string",
    "boolean": "a boolean",
    "null": "null",
    "array": "an array",
    "object": "an object",
}
# Used only when a schema file cannot be read: the allowed keys and the
# evidence enums the shipped schemas define, kept as a manual fallback.
FALLBACK_STATE_KEYS = {
    "": {"schema_version", "project", "decisions", "evidence", "tasks",
         "privacy", "constraints", "preferences", "rejected_options",
         "success_criteria", "open_questions", "risks", "files"},
    "project": {"project_id", "name", "goal", "status", "current_phase",
                "last_verified"},
    "evidence": {"id", "claim", "source", "verification", "freshness",
                 "confidence", "observed_at"},
    "decisions": {"id", "claim", "status", "source", "supersedes",
                  "approved_by", "date"},
    "tasks": {"id", "title", "status", "next_step", "owner", "blocker",
              "evidence_ids"},
    "risks": {"id", "description", "type", "impact", "how_to_verify"},
    "files": {"path", "purpose", "must_inspect"},
    "privacy": {"reviewed", "redactions"},
}
FALLBACK_REGISTRY_KEYS = {
    "": {"registry_version", "projects"},
    "projects": {"project_id", "name", "passport_path", "status",
                 "next_action", "last_verified"},
}


def load_schema(filename):
    """Read a shipped JSON Schema; return None when it is unavailable."""
    try:
        return json.loads((SCHEMA_DIR / filename).read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return None


def check_schema(value, schema, path, errors):
    """Apply the subset of JSON Schema the shipped schemas use.

    Covers type (single or list), enum, required, properties,
    additionalProperties: false, items, and minLength — enough to keep
    this validator in parity with schemas/*.schema.json without any
    third-party dependency.
    """
    label = path or "top level"
    types = schema.get("type")
    if types is not None:
        type_list = types if isinstance(types, list) else [types]
        if not any(_TYPE_CHECKS[t](value) for t in type_list if t in _TYPE_CHECKS):
            if len(type_list) == 1:
                errors.append(f"{label} must be {_TYPE_PHRASES[type_list[0]]}")
            else:
                names = " or ".join(_TYPE_PHRASES[t] for t in type_list)
                errors.append(f"{label} must be {names}")
            return
    enum = schema.get("enum")
    if enum is not None and value not in enum:
        errors.append(
            f"{label} has invalid value {value!r}; expected one of: {', '.join(enum)}"
        )
        return
    if isinstance(value, str) and "minLength" in schema:
        if len(value) < schema["minLength"]:
            errors.append(f"{label} must not be empty")
    if isinstance(value, dict):
        for key in schema.get("required", []):
            if key not in value:
                errors.append(f"{label} is missing required field: {key}")
        properties = schema.get("properties", {})
        if schema.get("additionalProperties") is False:
            for key in value:
                if key not in properties:
                    if path:
                        errors.append(
                            f"{label} contains unknown field '{key}' "
                            "(not allowed by the schema)"
                        )
                    else:
                        errors.append(
                            f"Unknown field '{key}' at the top level "
                            "(not allowed by the schema)"
                        )
        for key, subschema in properties.items():
            if key in value:
                child = f"{path}.{key}" if path else key
                check_schema(value[key], subschema, child, errors)
    if isinstance(value, list) and isinstance(schema.get("items"), dict):
        for index, item in enumerate(value):
            check_schema(item, schema["items"], f"{path}[{index}]", errors)


def check_fallback_keys(data, allowed, errors):
    """additionalProperties fallback for when a schema file is missing."""
    for key in data:
        if key not in allowed.get("", set()):
            errors.append(
                f"Unknown field '{key}' at the top level (not allowed by the schema)"
            )
    for section in ["project", "privacy"]:
        value = data.get(section)
        if isinstance(value, dict):
            for key in value:
                if key not in allowed.get(section, set()):
                    errors.append(
                        f"{section} contains unknown field '{key}' "
                        "(not allowed by the schema)"
                    )
    for collection in ["decisions", "evidence", "tasks", "risks", "files"]:
        items = data.get(collection)
        if not isinstance(items, list):
            continue
        for index, item in enumerate(items):
            if isinstance(item, dict):
                for key in item:
                    if key not in allowed.get(collection, set()):
                        errors.append(
                            f"{collection}[{index}] contains unknown field '{key}' "
                            "(not allowed by the schema)"
                        )


def find_duplicates(ids):
    """Duplicate values from a list, safe for unhashable or mixed types."""
    seen, duplicates = [], []
    for value in ids:
        if value in seen and value not in duplicates:
            duplicates.append(value)
        seen.append(value)
    return duplicates


def as_list(data, key, errors):
    """Return data[key] as a list; record an error and return [] otherwise."""
    value = data.get(key, [])
    if not isinstance(value, list):
        errors.append(f"{key} must be an array")
        return []
    return value


def check_collection(data, collection, state_key, allowed, required_fields, errors,
                     schema_covers_enum=False):
    """Validate one ledger collection; return the set of its string IDs.

    When the shipped schema was loaded, check_schema already reports an
    invalid state value for these fields; the manual check is then skipped
    so the same problem is not reported twice in different words.
    """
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
        if item_id is not None and not isinstance(item_id, str):
            errors.append(f"{collection}[{index}] id must be a string")
        elif item_id:
            ids.append(item_id)
        state = item.get(state_key)
        if not isinstance(state, str) or state not in allowed:
            if not schema_covers_enum:
                errors.append(f"{collection}[{index}] has invalid {state_key}: {state}")
    duplicates = find_duplicates(ids)
    if duplicates:
        errors.append(f"Duplicate IDs in {collection}: {', '.join(duplicates)}")
    return set(ids)


def report(errors, warnings, strict=False):
    for warning in warnings:
        print(f"WARNING: {warning}")
    for error in errors:
        print(f"ERROR: {error}")
    if errors or (strict and warnings):
        print(f"\nFAILED: {len(errors)} error(s), {len(warnings)} warning(s)")
        return 1
    print(f"PASSED: basic structure valid; {len(warnings)} warning(s)")
    print("Note: heuristic checks cannot guarantee that the file is free of sensitive information.")
    return 0


def validate_registry(data, raw):
    errors, warnings = [], []
    if not isinstance(data, dict):
        errors.append(f"JSON root must be an object, got {type(data).__name__}")
        errors.extend(scan_secrets(raw))
        return errors, warnings
    version = data.get("registry_version")
    if not version:
        errors.append("Missing required top-level field: registry_version")
    elif not isinstance(version, str):
        errors.append("registry_version must be a string")
    registry_schema = load_schema("project-registry.schema.json")
    if registry_schema is not None:
        check_schema(data, registry_schema, "", errors)
    else:
        for key in data:
            if key not in FALLBACK_REGISTRY_KEYS[""]:
                errors.append(
                    f"Unknown field '{key}' at the top level "
                    "(not allowed by the schema)"
                )
    projects = data.get("projects", [])
    if not isinstance(projects, list):
        errors.append("projects must be an array")
        errors.extend(scan_secrets(raw))
        return list(dict.fromkeys(errors)), warnings
    ids = []
    for index, entry in enumerate(projects):
        if not isinstance(entry, dict):
            errors.append(f"projects[{index}] must be an object")
            continue
        for field in ["project_id", "name", "passport_path", "status", "next_action"]:
            if not entry.get(field):
                errors.append(f"projects[{index}] is missing required field: {field}")
            elif not isinstance(entry.get(field), str):
                errors.append(f"projects[{index}] {field} must be a string")
        if registry_schema is None:
            for key in entry:
                if key not in FALLBACK_REGISTRY_KEYS["projects"]:
                    errors.append(
                        f"projects[{index}] contains unknown field '{key}' "
                        "(not allowed by the schema)"
                    )
        last_verified = entry.get("last_verified")
        if last_verified is not None and not isinstance(last_verified, str):
            errors.append(f"projects[{index}] last_verified must be a string")
        status = entry.get("status")
        if not isinstance(status, str) or status not in PROJECT_STATES:
            # With the schema loaded, check_schema reports this enum itself.
            if registry_schema is None:
                errors.append(f"projects[{index}] has invalid status: {status}")
        project_id = entry.get("project_id")
        if project_id is not None and not isinstance(project_id, str):
            errors.append(f"projects[{index}] project_id must be a string")
        elif project_id:
            ids.append(project_id)
    duplicates = find_duplicates(ids)
    if duplicates:
        errors.append(f"Duplicate project IDs in registry: {', '.join(duplicates)}")
    errors.extend(scan_secrets(raw))
    return list(dict.fromkeys(errors)), warnings


def validate_markdown(raw):
    errors, warnings = [], []
    headings = []
    for match in HEADING_RE.finditer(raw):
        heading = re.sub(r"^\d+\.\s*", "", match.group(1).strip().lower())
        headings.append(heading)
    for label, key in PASSPORT_SECTIONS:
        if not any(key in heading for heading in headings):
            errors.append(f"Missing required passport section: {label}")
    errors.extend(scan_secrets(raw))
    return errors, warnings


def validate_state(data, raw):
    errors, warnings = [], []
    if not isinstance(data, dict):
        errors.append(f"JSON root must be an object, got {type(data).__name__}")
        errors.extend(scan_secrets(raw))
        return errors, warnings
    required = ["schema_version", "project", "decisions", "evidence", "tasks", "privacy"]
    for key in required:
        if key not in data:
            errors.append(f"Missing required top-level field: {key}")

    schema_version = data.get("schema_version")
    if "schema_version" in data and (
        not isinstance(schema_version, str) or not schema_version.strip()
    ):
        errors.append("schema_version must be a non-empty string")

    project = data.get("project", {})
    if not isinstance(project, dict):
        errors.append("project must be an object")
        project = {}
    for key in ["project_id", "name", "goal", "status"]:
        if not project.get(key):
            errors.append(f"Missing project.{key}")
    state_schema = load_schema("project-state.schema.json")
    project_status = project.get("status")
    if not isinstance(project_status, str) or project_status not in PROJECT_STATES:
        # With the schema loaded, check_schema reports this enum itself.
        if state_schema is None:
            errors.append(f"Invalid project.status: {project_status}")

    if state_schema is not None:
        check_schema(data, state_schema, "", errors)
    else:
        check_fallback_keys(data, FALLBACK_STATE_KEYS, errors)
        for key in ["project_id", "name", "goal"]:
            value = project.get(key)
            if value is not None and not isinstance(value, str):
                errors.append(f"project.{key} must be a string")

    for key in STRING_ARRAY_FIELDS:
        if key not in data:
            continue
        value = data[key]
        if not isinstance(value, list):
            errors.append(f"{key} must be an array")
            continue
        for index, entry in enumerate(value):
            if not isinstance(entry, str):
                errors.append(f"{key}[{index}] must be a string")

    decision_ids = check_collection(
        data, "decisions", "status", DECISION_STATES,
        ["id", "claim", "status", "source"], errors,
        schema_covers_enum=state_schema is not None,
    )
    check_collection(
        data, "tasks", "status", TASK_STATES,
        ["id", "title", "status", "next_step"], errors,
        schema_covers_enum=state_schema is not None,
    )
    evidence_ids = check_collection(
        data, "evidence", "verification", VERIFICATION_STATES,
        ["id", "claim", "source", "verification"], errors,
        schema_covers_enum=state_schema is not None,
    )

    for index, item in enumerate(as_list(data, "evidence", [])):
        if isinstance(item, dict):
            freshness = item.get("freshness")
            if freshness is not None and (
                not isinstance(freshness, str) or freshness not in FRESHNESS_STATES
            ):
                # With the schema loaded, check_schema reports this enum itself.
                if state_schema is None:
                    errors.append(f"evidence[{index}] has invalid freshness: {freshness}")
            if state_schema is None:
                confidence = item.get("confidence")
                if confidence is not None and (
                    not isinstance(confidence, str)
                    or confidence not in CONFIDENCE_STATES
                ):
                    errors.append(
                        f"evidence[{index}] has invalid confidence: {confidence}"
                    )
                observed_at = item.get("observed_at")
                if observed_at is not None and not isinstance(observed_at, str):
                    errors.append(f"evidence[{index}] observed_at must be a string")

    for index, decision in enumerate(as_list(data, "decisions", [])):
        if not isinstance(decision, dict):
            continue
        supersedes = decision.get("supersedes")
        if supersedes is None:
            continue
        if not isinstance(supersedes, str):
            errors.append(f"decisions[{index}] supersedes must be a string")
        elif supersedes == decision.get("id"):
            errors.append(f"decisions[{index}] supersedes itself: {supersedes}")
        elif supersedes not in decision_ids:
            errors.append(
                f"decisions[{index}] supersedes unknown decision id: {supersedes}"
            )

    evidence_by_id = {
        item["id"]: item
        for item in as_list(data, "evidence", [])
        if isinstance(item, dict) and isinstance(item.get("id"), str)
    }
    for index, task in enumerate(as_list(data, "tasks", [])):
        if not isinstance(task, dict):
            continue
        refs = task.get("evidence_ids")
        if refs is None:
            refs = []
        if not isinstance(refs, list):
            errors.append(f"tasks[{index}] evidence_ids must be an array")
            refs = []
        valid_refs = []
        for ref in refs:
            if not isinstance(ref, str):
                errors.append(f"tasks[{index}] evidence_ids entries must be strings")
                continue
            valid_refs.append(ref)
            if ref not in evidence_ids:
                errors.append(f"tasks[{index}] references unknown evidence id: {ref}")
        if task.get("status") == "DONE" and not valid_refs:
            warnings.append(f"tasks[{index}] is DONE but has no evidence_ids; verify completion manually")
        if task.get("status") == "DONE":
            for ref in valid_refs:
                evidence = evidence_by_id.get(ref)
                if evidence is not None and evidence.get("verification") != "VERIFIED":
                    warnings.append(
                        f"tasks[{index}] is DONE but evidence {ref} is {evidence.get('verification')}; verify completion manually"
                    )

    risk_ids = []
    for index, risk in enumerate(as_list(data, "risks", errors)):
        if not isinstance(risk, dict):
            errors.append(f"risks[{index}] must be an object")
            continue
        for field in ["id", "description", "type"]:
            if not risk.get(field):
                errors.append(f"risks[{index}] is missing required field: {field}")
        risk_id = risk.get("id")
        if risk_id is not None and not isinstance(risk_id, str):
            errors.append(f"risks[{index}] id must be a string")
        elif risk_id:
            risk_ids.append(risk_id)
        risk_type = risk.get("type")
        if not isinstance(risk_type, str) or risk_type not in RISK_TYPES:
            # With the schema loaded, check_schema reports this enum itself.
            if state_schema is None:
                errors.append(f"risks[{index}] has invalid type: {risk_type}")
    risk_duplicates = find_duplicates(risk_ids)
    if risk_duplicates:
        errors.append(f"Duplicate IDs in risks: {', '.join(risk_duplicates)}")

    for index, entry in enumerate(as_list(data, "files", errors)):
        if not isinstance(entry, dict):
            errors.append(f"files[{index}] must be an object")
        elif not entry.get("path"):
            errors.append(f"files[{index}] is missing required field: path")

    privacy = data.get("privacy", {})
    if not isinstance(privacy, dict):
        errors.append("privacy must be an object")
    elif "reviewed" not in privacy or "redactions" not in privacy:
        errors.append("privacy must contain reviewed and redactions")
    else:
        if not isinstance(privacy.get("reviewed"), bool):
            errors.append("privacy.reviewed must be a boolean")
        elif privacy.get("reviewed") is not True:
            warnings.append("Privacy review is not marked complete")
        redactions = privacy.get("redactions")
        if not isinstance(redactions, list) or any(
            not isinstance(entry, str) for entry in redactions
        ):
            errors.append("privacy.redactions must be an array of strings")

    errors.extend(scan_secrets(raw))
    return list(dict.fromkeys(errors)), warnings


def main():
    parser = argparse.ArgumentParser(
        description="Validate a Context Passport state, registry, or Markdown passport file."
    )
    parser.add_argument("file", type=Path, help="Path to the passport file (.json or .md)")
    parser.add_argument(
        "--strict", action="store_true",
        help="Also fail (exit 1) when warnings are present.",
    )
    args = parser.parse_args()

    try:
        raw = args.file.read_text(encoding="utf-8")
    except FileNotFoundError:
        print(f"ERROR: file not found: {args.file}")
        return 2
    except (OSError, UnicodeDecodeError) as exc:
        print(f"ERROR: could not read file: {args.file}: {exc}")
        return 2

    if args.file.suffix.lower() == ".md":
        if "passport" not in args.file.name.lower():
            print(
                f"SKIPPED: {args.file.name} is not a passport Markdown file; "
                "only passport files (PROJECT-PASSPORT.md) are validated as passports."
            )
            return 0
        errors, warnings = validate_markdown(raw)
        return report(errors, warnings, args.strict)

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        print(f"ERROR: invalid JSON at line {exc.lineno}, column {exc.colno}: {exc.msg}")
        return 2

    if not isinstance(data, dict):
        errors = [f"JSON root must be an object, got {type(data).__name__}"]
        errors.extend(scan_secrets(raw))
        return report(errors, [], args.strict)
    if "projects" in data and "project" not in data:
        errors, warnings = validate_registry(data, raw)
    else:
        errors, warnings = validate_state(data, raw)
    return report(errors, warnings, args.strict)


if __name__ == "__main__":
    sys.exit(main())
