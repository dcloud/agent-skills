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
| [ignis-kickoff](skills/ignis-kickoff/) | Spec, batched commit-sized step plan, and feature worktree for delegating implementation to Claude |
| [ignis-tests](skills/ignis-tests/) | Claude records lean, justified test scenarios and empty test stubs; the human writes the test bodies, then Claude reviews them for gaps |
| [ignis-implement](skills/ignis-implement/) | Claude writes the real implementation for one batch, one small commit per step, against human-written tests it never touches |
| [ignis-review](skills/ignis-review/) | Independent agent review of a batch with checks, optional mutation testing, and `fixup!` commits for blockers |
| [ignis-walkthrough](skills/ignis-walkthrough/) | Commit-by-commit human review with diffs, autosquash, and `range-diff` after revisions |

### Workflows

- **vade** — the human writes the code; Claude plans, scaffolds, and reviews.
- **ignis** — Claude writes the implementation in small reviewable batches; the human writes the tests and owns the spec and the merge. Claude never offers to write tests. Per batch: `ignis-tests → ignis-implement → ignis-review → ignis-walkthrough` (spike batches implement before tests).

## Specs

Design documents live in `docs/superpowers/specs/`.
