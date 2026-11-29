---
name: ignis-kickoff
description: Use when the user wants to delegate implementation of a new project or feature to Claude while keeping the work reviewable in small batches of commits; produces a spec, a batched step plan, and a native Claude Code worktree under .claude/worktrees/. Not for when the human writes the code (that is vade).
---

# Ignis: Kickoff

*ignis aurum probat — fire tests gold*

Claude writes the code. The human writes the tests and owns the spec and the merge. This skill produces the contract everything else is built and reviewed against.

## The Ignis Workflow

```
ignis-kickoff → [ for each batch: ignis-tests → ignis-implement → ignis-review → ignis-walkthrough ] → merge
```

Spike batches swap the first two: `ignis-implement → ignis-tests`.

## Who Does What

| | Claude | Human |
|---|--------|-------|
| **Spec & plan** (`ignis-kickoff`) | Asks questions, drafts the spec and step plan | Answers, decides, approves |
| **Tests** (`ignis-tests`) | Temporary placeholder signatures; test scenarios; empty test stubs; gap review | **Writes the test bodies**; keeps/cuts scenarios |
| **Code** (`ignis-implement`) | **Writes all the real implementation**, one small commit per step | — |
| **Agent review** (`ignis-review`) | Independent review; fixes blockers as `fixup!` commits | — |
| **Human review** (`ignis-walkthrough`) | Presents each commit, applies requested changes | Accepts or requests changes, decides on merge |

Claude implements features. Claude does not write tests: it records what is worth testing and leaves empty stubs. Claude never offers to write tests; it writes one only when the human explicitly asks for that specific test.

Suggesting new scenarios is always welcome. Cases discovered during implementation or agent review go on a per-batch discovered-scenarios list (`.ignis/review/<batch>-discovered.md`); the human adds, defers, or cuts each one in `ignis-walkthrough`.

Placeholder signatures written by `ignis-tests` are not the implementation — they exist so the human's tests have something to fail against, and `ignis-implement` replaces them.

## Detect Mode

```bash
ls .ignis/project-spec.md 2>/dev/null
```

- **Not found** → New project mode
- **Found** → Feature mode: read it, do not re-ask settled decisions, skip to Phase 3

## Phase 1: Requirements (New Project)

Work through these one question at a time. Do not move on until the user confirms.

1. **Goal**: what the software does (one paragraph max)
2. **Non-goals**: what is explicitly out of scope
3. **Users/callers**: humans, services, CLI invocations
4. **Key behaviors**: the 3–5 things it must do — number them `R1`, `R2`, … so tests and commits can reference them
5. **Constraints**: performance, compatibility, security, deployment
6. **Success criteria**: how we'll know it's done

## Phase 2: Tech Stack (New Project)

Ask explicitly; never assume. Offer known preferences as suggestions only.

- Language, framework/runtime, dependency philosophy (batteries-included / curated / minimal)
- Package manager, build system, test runner, linter
- Mutation testing tool, if any (e.g. `mutmut`, `cargo-mutants`, Stryker) — "none" is a valid answer

## Phase 3: Feature Requirements (Feature Mode)

Goal, affected components, requirements (`R1`…), non-goals, success criteria. Keep it short.

## Phase 4: Step Plan

Break the work into **steps**, grouped into **batches**.

A step is one focused commit:
- Implements one function, type, or tightly coupled pair — not a module
- Targets roughly ≤ 200 changed lines (excluding tests)
- Never mixes refactoring with new behavior; a needed refactor is its own step, ahead of the step that depends on it
- Has a signature and a done condition specific enough to test against

A batch is 2–4 steps the human will review together. Group steps that share a theme so a review session has a coherent story.

Mark each batch with a mode:
- **tests-first** (default): human-owned tests exist before implementation
- **spike**: interfaces are not settled; implement first, write tests after. Use only when the user agrees, and say why in the plan.

Present the plan to the user and iterate until they approve it. Signatures and step boundaries are the user's call. Hold the approved spec and plan in the conversation — they are written to disk inside the worktree in Phase 7, not in the main checkout.

## Phase 5: Prepare the Main Checkout

Ignis uses Claude Code's native worktrees under `.claude/worktrees/`. Before creating one:

1. **Git repo with a commit.** New project in an empty directory: `git init`, then make an initial commit on `main` (Step 2's `.gitignore` is a good first commit). A worktree cannot branch from a repo with no commits.
2. **Ignore the worktrees directory.** Ensure the main checkout's `.gitignore` contains `.claude/worktrees/`. If it is missing, show the user the one-line change and commit it on `main` (`chore: ignore .claude/worktrees`) — this is the only commit ignis makes outside the feature branch. If the user prefers not to touch `.gitignore`, add the line to `.git/info/exclude` instead.
3. **Base branch.** New worktrees branch from the remote's default branch (`worktree.baseRef: "fresh"`), or from local `HEAD` if there is no remote. If local `main` has commits not on `origin/main` (`git rev-list --count origin/main..main`), warn the user that the worktree will not include them, and offer: push first, or continue anyway.

## Phase 6: Enter the Worktree

Use the **EnterWorktree** tool with `name: "ignis-<name>"`. This creates `.claude/worktrees/ignis-<name>/` on branch `worktree-ignis-<name>` and moves the session into it. Every file from here on is written inside the worktree.

Do not use `git worktree add` directly — the native tool handles `.worktreeinclude` (copying gitignored files like `.env`), session tracking, and re-entry.

Tell the user:
- The worktree path, so they can open it in their editor to write tests
- **When this session ends, Claude Code asks whether to keep or remove the worktree. Choose Keep.** Remove deletes the branch and all unmerged work, plus `.ignis/progress.md` (gitignored files don't count as work).
- Later ignis skills, in any session started from the main checkout, re-enter this worktree automatically. `claude --worktree ignis-<name>` also opens it directly.

## Phase 7: Write Spec, Plan, and Bootstrap

`.ignis/project-spec.md` (new project) or `.ignis/features/YYYYMMDD-<name>.md` (feature):

```markdown
# [Name]

## Goal
## Non-Goals
## Requirements
- R1: …
## Tech Stack            <!-- project spec only -->
- Language / Framework / Dependency philosophy / Package manager
- Test runner / Linter / Mutation testing: [tool or "none"]
## Architecture          <!-- brief: components + data flow -->
## Success Criteria
```

`.ignis/plans/<name>.md`:

```markdown
# Plan: [name]
Spec: [path]  ·  Branch: worktree-ignis-[name]

## B1 — [theme] · tests-first
### B1.1 `parse_config(path: str) -> dict`
- Purpose: [one line] (R1)
- Files: src/config.py
- Done when: [observable behavior]
### B1.2 …

## B2 — [theme] · spike
- Why spike: [reason]
### B2.1 …
```

**New projects only:** identify the stack's canonical bootstrap command (`cargo new`, `uv init`, `zig init`, `go mod init`, `npm create vite@latest`, `mix new`, …). Show it and wait for approval. Never hand-craft what a bootstrap command would create. If it fails, stop and report.

Ensure `.gitignore` contains:

```
.ignis/review/
.ignis/progress.md
```

Do not ignore `.ignis/` itself — the spec and plan are committed so they are reviewable.

Record `git rev-parse HEAD` now as the **branch base** (it goes in progress.md below). Then commit the spec, plan, gitignore, and bootstrap output as the branch's first commit:

```
docs: ignis spec and plan for <name>

Ignis-Step: B0
```

Create `.ignis/progress.md`:

```markdown
# Progress: [name]
Plan: .ignis/plans/[name].md
Worktree: .claude/worktrees/ignis-[name]  ·  Branch: worktree-ignis-[name]
Branch base: [sha of the commit the branch started from]

| Batch | Mode | Status | Start | Reviewed head |
|-------|------|--------|-------|---------------|
| B1 | tests-first | pending | | |

## Deferred scenarios
<!-- discovered scenarios the human deferred in ignis-walkthrough; ignis-tests shows these first -->
```

Status values:
- tests-first: `pending → tests → implementing → implemented → agent-reviewed → in-walkthrough → accepted`
- spike: `pending → implementing → implemented → tests → agent-reviewed → in-walkthrough → accepted`

`Start` is the commit the batch builds on (HEAD before the batch's first commit). Whichever skill makes the batch's first commit records it.

## Handoff

- Summarize the plan: number of batches, steps, and which are spikes
- Say: "Run `ignis-tests` to start batch B1" (or `ignis-implement` if B1 is a spike)

## Principles

- The plan is a contract; every later skill checks work against it
- Small steps beat clever steps — if a step is hard to describe in one line, split it
- Every tech and scope decision belongs to the user
- A short, precise spec beats an exhaustive one
