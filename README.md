# Context Passport 2.2.1

<p align="center">
  <img src="logo.png" alt="Context Passport logo" width="320">
</p>

**The portable project-memory and AI handoff system.**

Context Passport helps people move ongoing work between AI assistants without losing important decisions, constraints, evidence, or progress. It creates user-owned Markdown and JSON records that can be attached, copied, or imported wherever the receiving platform supports them.

> Context Passport does not create shared memory between AI providers. It creates a portable, verifiable handoff that the user controls.

## What's new in 2.2

| Capability | What it adds |
|---|---|
| Context Migration | A complete handoff packet for switching AI assistants |
| Conflict Detector | A protocol for finding contradictions before work continues |
| Project Memory Engine | A registry for tracking multiple independent projects |
| Evidence Ledger | Sources and verification status for important claims |
| Decision History | Superseded decisions remain visible instead of disappearing |
| Privacy Gate | Secret scanning guidance and redaction manifest |
| Validator | A dependency-free Python script that validates all three passport formats (JSON state, JSON registry, Markdown) and fails when a likely secret is detected |
| Recovery Mode | Reconstructs project state from supplied files with uncertainty labels |

## Quick start

1. Install the **whole package**, not `SKILL.md` alone: copy the entire `context-passport` folder into your assistant's skill location (see `adapters/PLATFORM-NOTES.md`), or attach `SKILL.md` **together with the files in `templates/`**. `SKILL.md` refers to `templates/` throughout; on its own it cannot load them.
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

Requires Python 3.9+ and no third-party packages. If Python is not installed yet, get it from https://www.python.org/downloads/ (Windows/macOS) or your Linux distribution's package manager, then reopen the terminal. Use `python3` on macOS/Linux and `python` (or `py`) on Windows.

First move into the extracted package folder, then run the validator from there:

```bash
cd context-passport
python3 scripts/validate_passport.py templates/PROJECT-STATE.json
```

The same script validates all three passport formats, mirroring the schemas in `schemas/`: a JSON project state (`PROJECT-STATE.json`), a JSON project registry (`PROJECT-REGISTRY.json`), and a Markdown passport (`PROJECT-PASSPORT.md`, checked for its required section headings; other Markdown files such as `HANDOFF.md` are skipped, not misvalidated). For JSON state it checks required top-level and per-entry fields (including decision `claim` and `source`, and task `title` and `next_step`), the `constraints`, `preferences`, `rejected_options`, `success_criteria`, and `open_questions` string arrays, supported project, task, and decision statuses, duplicate IDs (including risks), evidence, risk, and file entry structure, cross-references (task `evidence_ids` must exist and be an array, a decision's `supersedes` must name an existing decision and cannot name itself), the types of `schema_version`, `privacy.reviewed`, and `privacy.redactions`, a warning when a `DONE` task rests on unverified evidence, and likely secret patterns. A detected likely secret is an **error**: the file fails validation. Malformed input (a non-object JSON root, `null` collections, a string where an array belongs) is reported as validation errors, not a crash. It is a local quality check, not a guarantee that a file contains no sensitive information. Run the automated test suite with `python3 tests/run_tests.py`.

## Compatibility

The skill's core is plain Markdown and the data format is JSON. Use each platform's current custom-skill or instruction-import workflow. Installation paths and capabilities differ by product and version; see [`adapters/PLATFORM-NOTES.md`](adapters/PLATFORM-NOTES.md).

For platforms without skill loading, attach `SKILL.md`, the files in `templates/`, and the project passport to the conversation. `SKILL.md` on its own is not enough, because it loads its layouts from `templates/`.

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

## Support and license

Context Passport is a commercial product by Lytoos, distributed under the license in `LICENSE`: one license covers one buyer (an individual or a single company) who may install, customize, and use it on that buyer's own projects, personal or commercial, and the passports and handoff packets they create with it are fully theirs. Redistribution or resale of the package itself is not permitted.

Questions about licensing or a file that does not work as documented: contact Lytoos through the seller page where you purchased this product, or via GitHub: https://github.com/lytoos7. Include the product version (see the top of this README), your platform and its version, and the exact validator output if the validator is involved.
