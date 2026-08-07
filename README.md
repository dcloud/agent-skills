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
| [programming-tutor](skills/programming-tutor/) | Tutor mode: gives hints, stubs, and feedback without writing complete implementations |
| [vade-kickoff](skills/vade-kickoff/) | Requirements gathering, tech stack selection, and spec file generation; adapts to new projects and feature additions |
| [vade-scaffold](skills/vade-scaffold/) | Bootstrap projects with native tooling and add project-specific source stubs and test skeletons |
| [vade-feedback](skills/vade-feedback/) | In-progress code review with scope-aware inline or file-based feedback in `.vade/review/` |
| [vade-review](skills/vade-review/) | Pre-merge review in an isolated `.vade/worktrees/` worktree with merge readiness recommendation |

## Specs

Design documents live in `docs/superpowers/specs/`.
