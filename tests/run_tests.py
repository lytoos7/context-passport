#!/usr/bin/env python3
"""Automated tests for scripts/validate_passport.py. No third-party packages.

Run from anywhere:  python3 tests/run_tests.py
Exit code 0 means every case behaved as expected.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VALIDATOR = ROOT / "scripts" / "validate_passport.py"
FIXTURES = Path(__file__).resolve().parent / "fixtures"

# (label, file, expected exit code, substring that must appear in output)
# A case may add a 5th element (extra CLI arguments, e.g. ["--strict"]) and
# a 6th (a substring that must NOT appear, e.g. a duplicated error message).
CASES = [
    ("template passes (privacy warning is intentional)",
     ROOT / "templates" / "PROJECT-STATE.json", 0, "Privacy review is not marked complete"),
    ("filled sample passes clean",
     ROOT / "examples" / "sample-project-state.json", 0, "PASSED"),
    ("duplicate task IDs fail",
     FIXTURES / "invalid-duplicate-ids.json", 1, "Duplicate IDs in tasks"),
    ("claim label used as decision status fails (reported once, by the schema check)",
     FIXTURES / "invalid-status.json", 1, "decisions[0].status has invalid value 'USER_PREFERENCE'",
     [], "has invalid status: USER_PREFERENCE"),
    ("decision without claim fails",
     FIXTURES / "invalid-missing-claim.json", 1, "missing required field: claim"),
    ("task without next_step fails",
     FIXTURES / "invalid-missing-next-step.json", 1, "missing required field: next_step"),
    ("unknown evidence reference fails",
     FIXTURES / "invalid-unknown-evidence-ref.json", 1, "references unknown evidence id"),
    ("evidence without verification fails",
     FIXTURES / "invalid-evidence-shape.json", 1, "missing required field: verification"),
    ("supersedes pointing nowhere fails",
     FIXTURES / "invalid-supersedes-ref.json", 1, "supersedes unknown decision id"),
    ("planted API key fails validation (secrets are errors, not warnings)",
     FIXTURES / "warning-secret.json", 1, "Possible common API key detected"),
    ("DONE task without evidence warns but passes",
     FIXTURES / "warning-done-no-evidence.json", 0, "DONE but has no evidence_ids"),
    ("DONE task backed by UNVERIFIED evidence warns but passes",
     FIXTURES / "warning-done-unverified-evidence.json", 0, "is DONE but evidence EVD-001 is UNVERIFIED"),
    ("registry template passes",
     ROOT / "templates" / "PROJECT-REGISTRY.json", 0, "PASSED"),
    ("registry with duplicate project IDs fails",
     FIXTURES / "invalid-registry-duplicate.json", 1, "Duplicate project IDs in registry"),
    ("Markdown passport template passes",
     ROOT / "templates" / "PROJECT-PASSPORT.md", 0, "PASSED"),
    ("Markdown sample passport passes",
     ROOT / "examples" / "sample-project-passport.md", 0, "PASSED"),
    ("Markdown file missing sections fails",
     FIXTURES / "invalid-passport.md", 1, "Missing required passport section"),
    ("missing file is a clean error",
     FIXTURES / "does-not-exist.json", 2, "file not found"),
    ("JSON root that is a list is a validation error, not a crash",
     FIXTURES / "invalid-root-list.json", 1, "JSON root must be an object"),
    ("null collections are validation errors, not a crash",
     FIXTURES / "invalid-null-collections.json", 1, "must be an array"),
    ("evidence_ids as a string is a validation error, not per-character checks",
     FIXTURES / "invalid-evidence-ids-string.json", 1, "evidence_ids must be an array"),
    ("secret inside a registry fails validation",
     FIXTURES / "invalid-registry-secret.json", 1, "Possible common API key detected"),
    ("syntactically broken JSON is a clean error",
     FIXTURES / "invalid-broken-json.json", 2, "invalid JSON"),
    ("non-passport Markdown is skipped, not misvalidated as a passport",
     ROOT / "templates" / "HANDOFF.md", 0, "is not a passport Markdown file"),
    ("redacted passwords pass (the validator's own remediation is not a secret)",
     FIXTURES / "valid-redacted-password.json", 0, "PASSED"),
    ("JSON-quoted password fails validation",
     FIXTURES / "invalid-secret-json-quoted.json", 1, "Possible password assignment detected"),
    ("JSON-quoted api_key fails validation",
     FIXTURES / "invalid-secret-json-quoted.json", 1, "Possible token assignment detected"),
    ("Markdown bold password label fails validation",
     FIXTURES / "invalid-passport-secret-bold.md", 1, "Possible password assignment detected"),
    ("unknown top-level key fails (additionalProperties parity with the schema)",
     FIXTURES / "invalid-unknown-key.json", 1, "Unknown field 'decisons'"),
    ("non-string project_id fails (type parity with the schema)",
     FIXTURES / "invalid-project-id-type.json", 1, "project.project_id must be a string"),
    ("evidence confidence outside the schema enum fails",
     FIXTURES / "invalid-evidence-confidence.json", 1, "evidence[0].confidence has invalid value 'EXTREME'"),
    ("non-string evidence observed_at fails",
     FIXTURES / "invalid-evidence-observed-at.json", 1, "evidence[0].observed_at must be a string or null"),
    ("unknown registry key fails (additionalProperties parity with the schema)",
     FIXTURES / "invalid-registry-unknown-key.json", 1, "Unknown field 'comment'"),
    ("secret in a registry whose projects is not a list is still scanned",
     FIXTURES / "invalid-registry-projects-secret.json", 1, "Possible common API key detected"),
    ("backticked [REDACTED] placeholder passes (not a secret)",
     FIXTURES / "valid-registry-backtick-redacted.json", 0, "PASSED"),
    ("backticked real password still fails validation",
     FIXTURES / "invalid-registry-backtick-secret.json", 1, "Possible password assignment detected"),
    ("secret inside a non-object JSON root is still scanned",
     FIXTURES / "invalid-root-list-secret.json", 1, "Possible common API key detected"),
    ("backticked key with a real password fails validation",
     FIXTURES / "invalid-registry-backtick-key-secret.json", 1, "Possible password assignment detected"),
    ("backticked key with a [REDACTED] placeholder passes",
     FIXTURES / "valid-registry-backtick-key-redacted.json", 0, "PASSED"),
    ("backticked key with a real token fails validation",
     FIXTURES / "invalid-registry-backtick-token-secret.json", 1, "Possible token assignment detected"),
    ("backticked key with a [REDACTED] token placeholder passes",
     FIXTURES / "valid-registry-backtick-token-redacted.json", 0, "PASSED"),
    ("credential glued to a [REDACTED] prefix fails validation",
     FIXTURES / "invalid-glued-redacted.json", 1, "Possible password assignment detected"),
    ("invalid project status is reported once, by the schema check",
     FIXTURES / "invalid-project-status.json", 1, "project.status has invalid value 'BOGUS'",
     [], "Invalid project.status"),
    ("--strict fails on a warnings-only file",
     FIXTURES / "warning-done-no-evidence.json", 1, "FAILED", ["--strict"]),
    ("--strict still passes a clean file",
     ROOT / "examples" / "sample-project-state.json", 0, "PASSED", ["--strict"]),
]


def main():
    failures = 0
    for case in CASES:
        label, path, want_code, want_text = case[:4]
        extra_args = case[4] if len(case) > 4 else []
        forbidden = case[5] if len(case) > 5 else None
        result = subprocess.run(
            [sys.executable, str(VALIDATOR), *extra_args, str(path)],
            capture_output=True, text=True,
        )
        output = result.stdout + result.stderr
        ok = result.returncode == want_code and want_text in output
        if forbidden is not None and forbidden in output:
            ok = False
        print(f"{'PASS' if ok else 'FAIL'}: {label}")
        if not ok:
            failures += 1
            print(f"  expected exit {want_code} and text {want_text!r}")
            if forbidden is not None:
                print(f"  text that must not appear: {forbidden!r}")
            print(f"  got exit {result.returncode} and output:\n{output}")
    print(f"\n{len(CASES) - failures}/{len(CASES)} tests passed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
