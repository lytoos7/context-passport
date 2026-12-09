# Changelog

## 2.2.2 - 2026-12-09
- A JSON file whose root is not an object (for example a list) is now secret-scanned before validation returns, so a credential embedded in it is reported specifically instead of only producing the root-type error; the exit code is unchanged.
- The secret scanner now accepts a backtick after the key as well as around the value (`` `password`: `secret` `` and `` `api_key`: `token` `` in Markdown notes), in both directions: backticked real credentials are detected and backticked `[REDACTED]` placeholders still pass. The redaction exemption is now strict — only a complete `[REDACTED]` or bare `REDACTED` placeholder qualifies, so a credential glued to a placeholder prefix (`password: [REDACTED]realpassword`) is detected instead of slipping through.
- Invalid enum values (project status, decision/task status, evidence verification/freshness, risk type, registry status) are no longer reported twice when the shipped schemas are loaded: the schema check reports each one, and the built-in manual checks now only run for those fields when a schema file is unavailable, so fallback coverage is unchanged.
- Test suite grew from 36 to 45 cases, including regressions for the non-object-root secret scan, backticked password and token assignments in both directions, the glued-placeholder credential, single-report enum errors, and the previously untested `--strict` flag (warnings-only file fails, clean file still passes).

## 2.2.1
- Replaced the truncated MIT license with the Lytoos commercial license (see `LICENSE`) and removed three internal media-generation artifact files from the repository root; `media-generation-*.json` is now git-ignored.
- Validator hardening: malformed JSON (non-object root, `null` or wrongly typed collections, string `evidence_ids`, unhashable or mixed-type IDs, unreadable files) now produces validation errors instead of Python tracebacks.
- Secret scanning is broader (Stripe, GitHub, AWS, Slack, JWT, Bearer, credentialed database URIs, more key formats), now also covers project registries, and a detected secret now **fails** validation instead of only warning. A `--strict` flag additionally fails on warnings.
- Markdown validation now checks real section headings (including Preferences, Rejected options, Files and environment, Change history, and Open questions) instead of raw substrings, and non-passport Markdown files (such as `HANDOFF.md`) are skipped instead of being misvalidated as passports.
- The validator now checks the schema fields it previously skipped: `constraints`, `preferences`, `rejected_options`, `success_criteria`, `open_questions`, `schema_version` type, `privacy.reviewed`/`privacy.redactions` types, duplicate risk IDs, and self-referential `supersedes`.
- Both JSON Schemas now set `"additionalProperties": false` and define the optional evidence fields `observed_at`/`confidence` and the optional task field `owner` that SKILL.md describes; CI validates the shipped JSON files against the schemas.
- Documentation: the standalone-`SKILL.md` flow now states everywhere that the whole package (or at least `SKILL.md` plus `templates/`) must be installed or attached; platform notes cover ChatGPT/Custom GPTs, Claude Projects, Cursor, Windsurf, and GitHub Copilot; version references are aligned on 2.2.1; the sample passport matches the template (Date column, Files and environment, Change history, Open questions, Explicitly rejected, one project name); the open-source Contributing section was replaced with buyer Support and license terms.
- The local validator now loads the shipped JSON Schemas itself and enforces them (unknown fields, field types, and enums, including evidence `confidence` and `observed_at`) with built-in fallback checks when a schema file is unavailable, so the validator and the schemas cannot drift apart. The secret scanner no longer flags `[REDACTED]` or other placeholders and now detects JSON-quoted (`"password": "..."`, `"api_key": "..."`) and Markdown-bold (`**Password:** ...`) credential assignments. The license scope is stated identically in `LICENSE`, `README.md`, and `SKILL.md` (one buyer — an individual or a single company — on that buyer's own projects), with the seller page and the GitHub profile as support contacts.
- Maintenance: a registry whose `projects` is not an array is still secret-scanned before validation returns (previously the scan was skipped on that path); backticked `[REDACTED]` placeholders (`` password: `[REDACTED]` ``) no longer false-positive while backticked real credentials are still detected; the migration manifest template now states packet version 2.2.1 like everything else; the sample JSON state now lists the same rejected option as the sample Markdown passport; the `LICENSE` deliverables list no longer mentions videos.
- Test suite grew from 18 to 36 cases, including malformed-JSON, secret-failure, schema-parity, and redaction regressions.

## 2.2.0
- Validation now covers all three passport formats with one script: JSON project state, JSON project registry (new `schemas/project-registry.schema.json`), and Markdown passports (required-section check).
- Structured the last two free-form arrays in the state schema: `risks` entries now require `id`, `description`, and `type` (`ASSUMPTION`, `OPEN`, or `RISK`), and `files` entries require a `path`.
- The validator now warns when a task is marked `DONE` but the evidence it cites is still `UNVERIFIED`.
- The sample Markdown passport gained the Current snapshot and Privacy review sections, so both shipped Markdown documents pass the new check.
- Test suite grew from 12 to 18 cases; CI validates the registry and the Markdown template as well.

## 2.1.0
- Added the two packet templates that 2.0.0 referenced but did not ship: `templates/HANDOFF.md` and `templates/RECEIVING-AI-INSTRUCTIONS.md`.
- Gave the evidence ledger a structure: JSON Schema now defines evidence items (`id`, `claim`, `source`, `verification`, optional `freshness`), matching the Markdown passport columns.
- Aligned the Python validator with the JSON Schema: it now enforces required decision fields (`claim`, `source`), required task fields (`title`, `next_step`), evidence item structure, and cross-references (task `evidence_ids` must exist; a decision's `supersedes` must name an existing decision).
- Clarified the two status vocabularies in SKILL.md: claim labels are not decision statuses.
- Added `examples/sample-project-state.json`, a complete filled JSON example matching the sample passport.
- Added an automated test suite (`tests/`) and a GitHub Actions workflow that runs the validator and the tests.
- Stated explicitly that conflict detection and migration are instruction-driven; there is no automated sync service.
- The state template still ships with `privacy.reviewed` set to `false` on purpose: a fresh passport must be reviewed by its owner before it is shared.

## 2.0.0
- Added migration packet protocol for cross-assistant handoffs.
- Added multi-project registry template.
- Added structured JSON project state and JSON Schema.
- Added decision/evidence ledgers and superseded decision history.
- Added conflict, recovery, privacy, and receiving-AI protocols.
- Added dependency-free Python validator for basic JSON checks.
- Added sample project passport and sample handoff.
- Clarified platform-specific installation limitations.

## 0.1.0
- Initial portable context passport workflow.
