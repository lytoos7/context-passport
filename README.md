# Context Passport 2.2

<p align="center">
  <img src="logo.png" alt="Context Passport logo" width="320">
</p>

**The portable project-memory and AI handoff system.**

Context Passport helps people move ongoing work between AI assistants without losing important decisions, constraints, evidence, or progress. It creates user-owned Markdown and JSON records that can be attached, copied, or imported wherever the receiving platform supports them.

> Context Passport does not create shared memory between AI providers. It creates a portable, verifiable handoff that the user controls.

## What's new in 2.0

| Capability | What it adds |
|---|---|
| Context Migration | A complete handoff packet for switching AI assistants |
| Conflict Detector | A protocol for finding contradictions before work continues |
| Project Memory Engine | A registry for tracking multiple independent projects |
| Evidence Ledger | Sources and verification status for important claims |
| Decision History | Superseded decisions remain visible instead of disappearing |
| Privacy Gate | Secret scanning guidance and redaction manifest |
| Validator | A dependency-free Python script for basic JSON passport checks |
| Recovery Mode | Reconstructs project state from supplied files with uncertainty labels |

## Quick start

1. Open the `SKILL.md` instructions in an AI assistant that supports custom skills, or attach/paste them into a chat.
2. Provide the project files, existing documentation, and any previous passport.
3. Ask: **"Use Context Passport to initialize this project."**
4. Save the generated passport in your project repository.
5. When changing assistants, ask: **"Create a migration packet for my next AI assistant."**
6. Attach the packet to the receiving AI and ask it to follow `RECEIVING-AI-INSTRUCTIONS.md`.

## Example requests

- "Create a passport for this project."
- "Update my passport from the latest verified changes."
- "Prepare a migration packet from Gemini to Claude."
- "Audit this new plan against my confirmed decisions."
- "Find contradictions between the passport and these project files."
- "Recover the project state from these documents. Mark uncertain claims."
- "Show a portfolio overview of all project passports in this folder."
- "Validate this JSON passport and check for likely secrets."

## Repository structure

```text
context-passport/
├── SKILL.md
├── README.md
├── logo.png
├── CHANGELOG.md
├── LICENSE
├── templates/
│   ├── PROJECT-PASSPORT.md
│   ├── PROJECT-STATE.json
│   ├── PROJECT-REGISTRY.json
│   ├── MIGRATION-MANIFEST.md
│   ├── HANDOFF.md
│   └── RECEIVING-AI-INSTRUCTIONS.md
├── examples/
│   ├── sample-project-passport.md
│   ├── sample-project-state.json
│   └── sample-handoff.md
├── schemas/
│   ├── project-state.schema.json
│   └── project-registry.schema.json
├── scripts/
│   └── validate_passport.py
├── tests/
│   ├── run_tests.py
│   └── fixtures/
├── adapters/
│   └── PLATFORM-NOTES.md
└── docs/
    └── MIGRATION-PROTOCOL.md
```

## Validate a structured passport

Requires Python 3.9+ and no third-party packages.

```bash
python scripts/validate_passport.py templates/PROJECT-STATE.json
```

The same script validates all three passport formats, mirroring the schemas in `schemas/`: a JSON project state (`PROJECT-STATE.json`), a JSON project registry (`PROJECT-REGISTRY.json`), and a Markdown passport (`PROJECT-PASSPORT.md`, checked for its required sections). For JSON state it checks required top-level and per-entry fields (including decision `claim` and `source`, and task `title` and `next_step`), supported project, task, and decision statuses, duplicate IDs, evidence, risk, and file entry structure, cross-references (task `evidence_ids` must exist, a decision's `supersedes` must name an existing decision), a warning when a `DONE` task rests on unverified evidence, and likely secret patterns. It is a basic local quality check, not a guarantee that a file contains no sensitive information. Run the automated test suite with `python tests/run_tests.py`.

## Compatibility

The skill's core is plain Markdown and the data format is JSON. Use each platform's current custom-skill or instruction-import workflow. Installation paths and capabilities differ by product and version; see [`adapters/PLATFORM-NOTES.md`](adapters/PLATFORM-NOTES.md).

For platforms without skill loading, attach `SKILL.md` and the project passport to the conversation.

## Security

- Never store credentials, API keys, tokens, private keys, recovery codes, or session cookies.
- Review the migration manifest before sharing.
- Do not send a passport to another service without explicit user approval.
- Keep backups and use version control for important project records.

## Limitations

- Conflict detection and migration are performed by the AI following these instructions and templates. There is no automated synchronization service or app, and no live sync between AI accounts.
- It cannot read private chats from another provider unless the user supplies them or an authorized connector exposes them.
- It does not guarantee perfect recall or compliance by an AI assistant.
- It does not replace source control, tests, backups, or project documentation.
- The validator is heuristic and may miss secrets or flag harmless strings.
- Actual import behavior depends on the destination platform.

## Contributing

Please include:
1. The user problem being solved.
2. A concrete before/after example.
3. Compatibility and version notes.
4. Privacy and security implications.
5. A reproducible test or manual verification checklist.

Prefer small, testable improvements over generic prompt collections.
