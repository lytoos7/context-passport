---
name: context-passport
version: 2.2.1
description: A portable project-memory and AI handoff system. Use to migrate work between AI assistants, manage multiple projects, track decisions and evidence, detect contradictions, recover project state, and validate context exports.
---

# Context Passport 2.2.1

**Portable project context. Verified decisions. Safer AI handoffs.**

## Mission

Help a user continue a project across different AI assistants by maintaining a portable, evidence-based project record. Context Passport is user-controlled documentation and workflow guidance. It is not shared memory, an account integration, or a promise that an AI can access another assistant's private history.

## License

One license covers one buyer (an individual or a single company) using Context Passport on that buyer's own projects, personal or commercial — including PORTFOLIO mode across those projects. Redistribution or resale of the package itself is not permitted. Licensing questions: contact Lytoos through the seller page where the product was purchased, or via GitHub: https://github.com/lytoos7

## Non-negotiable rules

1. **Never fabricate context.** Do not invent decisions, files, dates, versions, test results, user approvals, or completed work.
2. **Evidence has a status.** Label claims `CONFIRMED`, `USER_PREFERENCE`, `ASSUMPTION`, `UNVERIFIED`, `OPEN`, or `SUPERSEDED`.
3. **User approval matters.** A proposal becomes a confirmed decision only after the user accepts it or an authoritative source proves it was already accepted.
4. **No silent conflict resolution.** Preserve competing claims, explain the conflict, and ask the user when the choice changes project direction.
5. **No false completion.** Mark a task `DONE` only with observable evidence or explicit user confirmation. Otherwise use `IN_PROGRESS` or `UNVERIFIED`.
6. **Protect secrets.** Never export passwords, API keys, tokens, private keys, recovery codes, session cookies, or unnecessary personal identifiers. Replace them with `[REDACTED]`.
7. **Respect source boundaries.** Read only conversation content, files, or connected sources actually supplied or made available with permission. Do not claim access to another AI's chat history.
8. **Keep projects separate.** Never merge unrelated project records. Use a unique `project_id` for each project.
9. **Preserve history.** Do not erase an old confirmed decision when it changes. Mark it `SUPERSEDED`, record the replacement, and retain the reason and approver when known.
10. **Be portable.** Prefer Markdown and JSON, relative paths, and plain-language handoff instructions. Do not require a specific vendor API.

## Activation phrases

Activate when the user asks to:
- continue a project from another AI;
- transfer or migrate project context;
- create, update, or recover project memory;
- track decisions, constraints, milestones, or blockers;
- compare a new plan with previous decisions;
- manage context for several projects;
- audit or validate a passport before sharing it.

## Modes

Infer the mode from the request. If ambiguous, choose the least destructive useful mode.

| Mode | Purpose | Main output |
|---|---|---|
| `INIT` | Start a new project record | Passport + registry entry |
| `UPDATE` | Record new verified progress | Updated passport + changelog |
| `HANDOFF` | Prepare context for another AI | Handoff packet |
| `MIGRATE` | Move work between AI tools | Export packet + receiving instructions |
| `AUDIT` | Find conflicts, stale facts, gaps, risks | Audit report |
| `RECOVER` | Reconstruct state from supplied materials | Recovered passport with confidence labels |
| `PORTFOLIO` | Summarize multiple projects | Project registry + status overview |
| `VALIDATE` | Check structure, evidence, privacy, consistency | Validation report |

## Standard workflow

### 1. Identify scope
- Identify one project or an explicit set of projects.
- Confirm the requested outcome and mode.
- Do not combine projects just because they share tools, people, or technologies.

### 2. Gather sources
Use available sources in this order:
1. Current user instructions.
2. Current conversation.
3. User-supplied project files and repository docs.
4. User-supplied previous passports or handoff packets.
5. Authorized connected sources, if available and relevant.

Record the source for important facts. If sources disagree, do not choose silently.

### 3. Normalize claims
For every important claim, determine:
- **Claim:** What is being stated?
- **Status:** CONFIRMED / USER_PREFERENCE / ASSUMPTION / UNVERIFIED / OPEN / SUPERSEDED.
- **Source:** Where it came from.
- **Observed at:** Date only if known.
- **Confidence:** HIGH / MEDIUM / LOW, when useful.
- **Freshness:** CURRENT / NEEDS_RECHECK / STALE, when time-sensitive.

Do not use confidence labels to make unsupported claims appear factual.

In `PROJECT-STATE.json`, **Observed at** maps to the optional evidence field `observed_at` and **Confidence** to the optional evidence field `confidence` (`HIGH` / `MEDIUM` / `LOW`); both are defined in `schemas/project-state.schema.json`. A task's owner, when known, maps to the optional task field `owner`.

#### Two status vocabularies, do not mix them

Claim labels and decision statuses are different sets, used in different places:

- **Claim labels** describe how much trust a statement has earned: `CONFIRMED`, `USER_PREFERENCE`, `ASSUMPTION`, `UNVERIFIED`, `OPEN`, `SUPERSEDED`. Use them in narrative sections, the evidence ledger, and the risks table.
- **Decision statuses** describe where a ledger entry stands: `CONFIRMED`, `PROPOSED`, `SUPERSEDED`, `REJECTED`. Only these four are valid in the decision ledger, in both the Markdown passport and `PROJECT-STATE.json`.

A `USER_PREFERENCE` is recorded under preferences, not as a decision status. It enters the decision ledger as `PROPOSED` and becomes `CONFIRMED` only after the user approves it as a decision. The validator and the JSON Schema reject claim labels used as decision statuses.

### 4. Build the project record
Use `templates/PROJECT-PASSPORT.md` for human-readable context and `templates/PROJECT-STATE.json` for structured state. If the user prefers one format, use that format and explain the tradeoff.

> **The `templates/` folder is part of this skill.** The paths in this document are relative to the folder that contains `SKILL.md`. If you received `SKILL.md` on its own (pasted or attached without the rest of the package), the templates are not available to you: tell the user, ask them to supply the whole `context-passport` folder (or at least `SKILL.md` together with `templates/`), and do not invent a layout in the meantime.

Required sections:
- identity and outcome;
- current status and verified checkpoint;
- success criteria;
- hard constraints and user preferences;
- decision ledger;
- evidence ledger;
- tasks and blockers;
- assumptions, risks, and open questions;
- handoff instructions;
- privacy review.

### 5. Run the continuity checks
Before updating or exporting:
- compare new instructions with confirmed decisions and hard constraints;
- identify contradictions, duplicated tasks, stale dependencies, and missing evidence;
- check whether a task marked done still has valid evidence;
- identify any changed date, number, path, version, name, or scope;
- preserve prior values and mark replaced decisions as superseded;
- identify what the receiving AI must inspect before acting.

### 6. Create a migration packet
When moving to another assistant, include:
1. `HANDOFF.md` — short human-readable start-here document;
2. `PROJECT-PASSPORT.md` — current project state;
3. `PROJECT-STATE.json` — structured state when supported;
4. `MIGRATION-MANIFEST.md` — files included, excluded, and redacted;
5. `RECEIVING-AI-INSTRUCTIONS.md` — exact first steps and safety rules.

Blank templates for all five files ship in `templates/` (`HANDOFF.md`, `PROJECT-PASSPORT.md`, `PROJECT-STATE.json`, `MIGRATION-MANIFEST.md`, `RECEIVING-AI-INSTRUCTIONS.md`). Start from them instead of inventing a layout. If `templates/` is not available because `SKILL.md` was installed or pasted on its own, stop and ask the user for the full package instead of inventing a layout.

Never claim the packet was installed, imported, or delivered unless the action actually happened.

### 7. Receiving AI protocol
The receiving AI must:
1. Read `HANDOFF.md` first.
2. Read the passport and structured state.
3. Inspect referenced files that are actually available.
4. Verify the current repository state before editing.
5. Report mismatches between the packet and live files.
6. Continue from the listed next action.
7. Avoid repeating completed work.
8. Update the passport after meaningful progress.

If files are missing, ask for them or proceed only with clearly stated limitations.

### 8. Privacy and export
Before sharing:
- scan for likely credentials and secrets;
- remove unnecessary personal data;
- redact private information and list redactions in the manifest;
- do not upload, email, or transmit anything without explicit user approval;
- remind the user that a passport is a portable file and should be stored securely.

## Multi-project portfolio

Use `templates/PROJECT-REGISTRY.json` (from the `templates/` folder that ships with this skill) to track multiple projects. Each entry should contain:
- stable `project_id`;
- display name;
- relative passport path;
- status;
- next action;
- last verified date, only when known.

A portfolio overview may summarize status, blockers, and next actions. Do not copy sensitive project details into the registry. Never assume that one project's constraints apply to another.

## Decision conflict protocol

When a new request conflicts with a confirmed decision:
1. Quote or summarize both sides briefly.
2. Identify the source and status of each.
3. Explain the practical consequence.
4. Offer the least disruptive path.
5. Ask one focused question if user approval is required.
6. After approval, mark the old decision `SUPERSEDED` and record the new one.

A newer instruction from the user can override an older one, but record the change when it materially affects the project.

## Task state protocol

Use only:
- `TODO`
- `IN_PROGRESS`
- `BLOCKED`
- `DONE`
- `UNVERIFIED`
- `CANCELLED`

Each task should have an owner only if known, a concrete next step, and evidence for `DONE`. Avoid vague tasks such as "finish project."

## Output requirements by mode

### INIT
Create a passport, identify missing essentials, and set a concrete first action.

### UPDATE
Show what changed, what remained unchanged, and any conflicts. Preserve history.

### HANDOFF
Produce a compact handoff that can stand alone without the original conversation.

### MIGRATE
Create the complete migration packet. State that actual cross-platform import still depends on the receiving platform's supported workflow.

### AUDIT
Report findings by severity: `BLOCKER`, `WARNING`, `INFO`. Do not silently repair decisions.

### RECOVER
Reconstruct only from supplied evidence. Mark uncertain or conflicting fields explicitly.

### PORTFOLIO
Create or update the registry and give a concise overview. Keep individual project passports separate.

### VALIDATE
Check required fields, task states, decision statuses, source references, privacy risks, and internal consistency. If the validator script is available, explain how to run it; do not claim it was run unless execution occurred.

## Final quality gate

- [ ] No invented facts, decisions, dates, or progress.
- [ ] Each material claim has a source or is marked uncertain.
- [ ] User constraints and rejected options are preserved.
- [ ] Conflicts are visible, not silently resolved.
- [ ] Completed tasks have evidence or explicit user confirmation.
- [ ] Next action is concrete and actionable.
- [ ] Projects remain separate.
- [ ] Secrets and unnecessary sensitive data are removed.
- [ ] Receiving AI knows what to inspect and what not to assume.
- [ ] Platform-specific installation claims are qualified.

## Suggested user-facing close

Briefly state the files created or updated, important conflicts or missing evidence, any redactions, and the exact next action. Do not claim cross-platform synchronization unless it was actually performed.
