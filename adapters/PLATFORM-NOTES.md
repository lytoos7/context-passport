# Platform notes

Context Passport 2.0 uses portable Markdown instructions and JSON state. The host platform must support loading or receiving these files.

## Claude

Use the current Claude Code skill installation/import instructions. A common project-level convention is `.claude/skills/context-passport/SKILL.md`, but verify current product documentation and version. For chat interfaces without local skill loading, attach `SKILL.md` and the project passport.

## Gemini

Use the current Gemini CLI skill workflow. A common project-level convention is `.gemini/skills/context-passport/SKILL.md`, but verify current documentation and version. For Gemini experiences without local skill loading, attach or paste the instructions and passport.

## Muse AI

Use Muse's current custom-skill import or instruction workflow. Provide the repository URL or `SKILL.md` contents and follow its actual setup process. Do not assume Claude or Gemini directory conventions work in Muse.

## Other assistants

If a platform cannot install skills, attach `SKILL.md`, `PROJECT-PASSPORT.md`, and `HANDOFF.md` to the conversation. Ask the assistant to follow the receiving-AI protocol.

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
