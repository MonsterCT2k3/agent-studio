# CLAUDE.md

@AGENTS.md

## Claude Code specifics

- Spec Kit commands are installed as skills in `.claude/skills/speckit-*`; invoke them as
  `/speckit-<name>` (hyphen, not dot). Do not hand-edit generated skills or `.specify/templates/`;
  use Spec Kit presets/overrides instead.
- Spec Kit does not update this file or `AGENTS.md`; keep them current manually and keep shared
  guidance in `AGENTS.md` only (no duplication here).
- Talk to the Product Owner in Vietnamese; keep code and technical contracts in English.
- Ask for approval before: installing system-level tools, adding dependencies not in the plan,
  creating remote repositories, or pushing.
