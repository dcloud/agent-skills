# claude-skills

This repository stores personal Claude Code skills following the [agentskills.io](https://agentskills.io) specification.

## Adding a Skill

1. Create `skills/<skill-name>/SKILL.md` in this repo
2. Symlink it into Claude's skills directory:
   ```bash
   ln -s ~/code/claude-skills/skills/<skill-name> ~/.claude/skills/<skill-name>
   ```
3. Update the skills table in `README.md`

## Conventions

- One directory per skill under `skills/`
- Supporting files (reference docs, scripts) go inside the skill directory
- Symlinks in `~/.claude/skills/` point to directories here, not to individual files
