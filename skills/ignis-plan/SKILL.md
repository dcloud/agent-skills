---
name: ignis-plan
description: "Ignis workflow step after ignis-kickoff: breaks the approved spec into batches of small, commit-sized steps, gets the human's approval on the batch outline before writing step details, chooses tests-first or spike per batch with the human, and writes the plan and progress tracker. Use only where ignis is already in use: ignis was started earlier in this session, or the project has .ignis/progress.md or an ignis worktree under .claude/worktrees/. Never use it to start ignis."
---

# Ignis: Plan

*ignis aurum probat — fire tests gold*

Turn the approved spec into a plan of small, reviewable commits. The plan is a contract: every later skill checks work against it.

## Step 0: Enter the Ignis Worktree

Ignis work happens only inside the worktree `ignis-kickoff` created under `.claude/worktrees/`. If the session is not already there:

```bash
git worktree list | rg '\.claude/worktrees/ignis-'
```

- One match → call the **EnterWorktree** tool with `path` set to it
- Several → ask the user which feature, then enter that one
- None → "No ignis worktree found. Run `ignis-kickoff` first." and stop

Never create a new worktree here. Once inside, read `.ignis/progress.md` and the spec it names, including every requirement's details (sections in the spec, or the detail files its index table links to). Planning is the one step that needs all of them. If progress.md already names a plan, this is a re-plan: ask what should change rather than starting over.

## Step 1: Outline — Get the Shape Approved First

Propose **batches only**: for each, a theme, the requirements it covers, the steps it will contain as one-line titles, and its mode. Keep it to a screen.

```markdown
B1 — config loading · tests-first · R1, R2
  B1.1 parse_config · B1.2 validate_config
B2 — HTTP client · spike · R3
  Why spike: the retry interface depends on what the library exposes
```

A batch is 2–4 steps the human will review together. Group steps that share a theme so a review session tells a coherent story. Prefer batches that deliver a working slice end to end over batches that build one layer at a time.

**Modes.** Explain these once, then ask per batch:
- **tests-first** (the default): Claude adds placeholder signatures, the human writes tests that fail against them, then Claude implements.
- **spike**: interfaces are not settled; Claude implements first, the human writes tests after. Tests written after reading code tend to restate it, so recommend spike only when the interface genuinely can't be known yet, and say why.

Iterate until the user approves the outline. Do not write step details before then — reordering batches is cheap now and expensive later.

## Step 2: Step Details

A step is one focused commit:
- Implements one function, type, or tightly coupled pair — not a module
- Targets roughly ≤ 200 changed lines (excluding tests)
- Never mixes refactoring with new behavior; a needed refactor is its own step, ahead of the step that depends on it
- Has a signature and a done condition specific enough to test against
- Names the requirement examples it satisfies, so `ignis-tests` can start from them

If a step is hard to describe in one line, split it. If a requirement example belongs to no step, the plan has a gap — fix it or tell the user.

`.ignis/plans/<name>.md`:

```markdown
# Plan: [name]
Spec: [path]  ·  Branch: worktree-ignis-[name]

## B1 — [theme] · tests-first
### B1.1 `parse_config(path: str) -> dict`
- Purpose: [one line] (R1)
- Files: src/config.py
- Done when: [observable behavior]
- Examples: R1 succeeds (valid file), R1 fails (missing file)
### B1.2 …

## B2 — [theme] · spike
- Why spike: [reason]
### B2.1 …
```

Show the plan. Signatures and step boundaries are the user's call; iterate until approved.

## Step 3: Write and Commit

Update `.ignis/progress.md`: set `Plan:` to the plan path, then add the batch table:

```markdown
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

Commit the plan:

```
docs: ignis plan for <name>

Ignis-Step: B0
```

## Handoff

- Summarize: number of batches and steps, which batches are spikes
- Say what happens next, concretely:
  - tests-first B1: "Run `ignis-tests`. Claude will add placeholder signatures and a test brief describing the success and failure outcomes for each function; you read the brief and write the tests; then `ignis-implement` writes the implementation."
  - spike B1: "Run `ignis-implement`. Claude writes B1 first; you write tests against the spec afterwards in `ignis-tests`."

## Principles

- Approve the shape before the details
- Small steps beat clever steps
- Every requirement example lands in some step
- Mode choices belong to the user
