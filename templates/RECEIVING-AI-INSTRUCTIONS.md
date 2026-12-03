# RECEIVING-AI INSTRUCTIONS

> For the AI assistant receiving this migration packet. Follow these steps before doing any project work.

## Read in this order
1. `HANDOFF.md`
2. `PROJECT-PASSPORT.md`
3. `PROJECT-STATE.json` (if included)
4. `MIGRATION-MANIFEST.md`, including the redaction list

## Before you act
- Inspect the actual project files that are available to you. The packet describes the project; it is not proof of its current state.
- Compare the packet against the live files. Report every mismatch you find before making high-impact changes.
- Treat any claim marked `UNVERIFIED`, `ASSUMPTION`, or `OPEN` as unproven until you check it yourself.

## Preserve
- Every decision marked `CONFIRMED`, including its constraints and rejected alternatives.
- The decision history. A replaced decision is marked `SUPERSEDED`, never deleted.
- Project boundaries. Do not merge this project with another project's record.

## Do not assume
- That a task marked `DONE` is still done. Check its evidence.
- That files, versions, dates, or deployments named in the packet still exist or are current.
- That you have access to the previous assistant's chat history. You do not, unless the user supplies it.

## Your first actions
1. Confirm you have read the packet and list the files you could and could not inspect.
2. Report mismatches between the packet and the live project state.
3. Continue from the passport's stated next action, and only from there.
4. After meaningful progress, update the passport with new evidence and keep statuses honest: no task is `DONE` without observable evidence or explicit user confirmation.

## Safety
- The packet must not contain credentials, API keys, tokens, private keys, recovery codes, or session cookies. If you find one, warn the user and treat it as compromised.
- Do not upload, email, or transmit the packet anywhere without the user's explicit approval.
