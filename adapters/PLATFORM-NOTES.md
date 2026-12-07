# Platform notes

Context Passport 2.2.1 uses portable Markdown instructions and JSON state. The host platform must support loading or receiving these files.

**Install the whole folder, never `SKILL.md` alone.** `SKILL.md` loads its layouts from `templates/`, so wherever the instructions below name a skill folder, copy the entire `context-passport` package (`SKILL.md`, `templates/`, and the rest) into it. If a platform only accepts pasted or attached files, attach `SKILL.md` together with the files in `templates/`.

## Claude Code

Use the current Claude Code skill installation/import instructions. A common project-level convention is the folder `.claude/skills/context-passport/` containing the whole package (so the skill file sits at `.claude/skills/context-passport/SKILL.md` with `templates/` beside it), but verify current product documentation and version. For chat interfaces without local skill loading, attach `SKILL.md`, the `templates/` files, and the project passport.

## Claude (chat and Projects)

Create a Project (or use a plain chat) and add `SKILL.md` plus the `templates/` files as project knowledge or attachments, then attach the project passport. Verify the current product's file limits and instructions before relying on this.

## Gemini

Use the current Gemini CLI skill workflow. A common project-level convention is the folder `.gemini/skills/context-passport/` containing the whole package (so the skill file sits at `.gemini/skills/context-passport/SKILL.md` with `templates/` beside it), but verify current documentation and version. For Gemini experiences without local skill loading, attach or paste the instructions, the `templates/` files, and the passport.

## ChatGPT and Custom GPTs

Paste `SKILL.md` into the custom instructions of a chat or the instructions field of a Custom GPT, and upload the `templates/` files (and the project passport) as knowledge/attachments. Without the template files attached, the assistant cannot load the layouts `SKILL.md` refers to.

## Cursor and Windsurf

Copy the whole package into the project (for example under `.context-passport/`) and reference `SKILL.md` from the editor's rules/instructions file, or attach `SKILL.md` and the `templates/` files in chat. Verify the current version's rules format.

## GitHub Copilot

Copy the whole package into the repository and point the Copilot instructions file at `SKILL.md`, or attach `SKILL.md` and the `templates/` files in Copilot Chat. Verify the current version's instruction-file conventions.

## Other assistants

If a platform cannot install skills, attach `SKILL.md`, the `templates/` files, `PROJECT-PASSPORT.md`, and `HANDOFF.md` to the conversation. Ask the assistant to follow the receiving-AI protocol.

## Compatibility checklist

Record product, version, test date, and result:
- [ ] Can load the skill instructions.
- [ ] Can read Markdown and JSON passport files.
- [ ] Can distinguish confirmed facts from assumptions.
- [ ] Can preserve decision history.
- [ ] Can identify a contradiction between handoff and supplied project files.
- [ ] Does not claim access to unavailable chat history.
- [ ] Does not mark unverified tasks as done.
- [ ] Can produce a privacy-reviewed handoff.

Do not label a platform "fully supported" until the checklist has been tested on that platform/version.
