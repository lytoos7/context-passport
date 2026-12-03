# Migration Protocol

## Purpose

A migration packet carries project context from one assistant to another. It does not copy private chat history or synchronize provider memory.

## Packet layout

```text
migration/
├── HANDOFF.md
├── PROJECT-PASSPORT.md
├── PROJECT-STATE.json
├── MIGRATION-MANIFEST.md
└── RECEIVING-AI-INSTRUCTIONS.md
```

## Preparing the packet

1. Identify one project.
2. Gather only user-authorized context and project files.
3. Separate confirmed facts from assumptions.
4. Update decision and evidence ledgers.
5. Run contradiction and stale-information checks.
6. Redact secrets and unnecessary personal data.
7. List included, excluded, and redacted items in the manifest.
8. Provide a concrete next action.

## Receiving the packet

1. Read `HANDOFF.md`.
2. Read `PROJECT-PASSPORT.md` and `PROJECT-STATE.json`.
3. Inspect actual files that are available.
4. Compare the packet against the live project state.
5. Report discrepancies before making high-impact changes.
6. Continue from the next action.
7. Update the passport with evidence after work is completed.

## Conflict examples

- Passport says framework A; repository manifest indicates framework B.
- Passport says feature is done; no code or test evidence exists.
- New request changes a previously confirmed platform or deadline.
- A dependency version in the passport differs from the lockfile.

Do not silently pick a side. Identify the source, freshness, and impact. Ask the user when the choice changes direction or creates risk.

## Safety

Never include secrets in the packet. A local heuristic scan is not a complete security audit. Review the final packet manually before sharing.
