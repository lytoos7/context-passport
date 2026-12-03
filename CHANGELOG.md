# Changelog

## 2.2.0
- Created the official GitHub release for the 2.x line (the 2.1.0 files shipped without one).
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
