# claude-skills

Personal Claude Code skills for use with the [agentskills.io](https://agentskills.io) specification.

## Usage

Skills live in `skills/`. To make them available to Claude Code, symlink into `~/.claude/skills/`:

```bash
ln -s ~/code/claude-skills/skills/ffmpeg ~/.claude/skills/ffmpeg
```

## Skills

| Skill | Description |
|---|---|
| [ffmpeg](skills/ffmpeg/) | Full ffmpeg reference for generating commands, filters, codecs, color grading, and haldCLUT workflows |

## Specs

Design documents live in `docs/superpowers/specs/`.
