---
name: ignis-implement
description: "Ignis workflow step: Claude implements the current batch of planned steps, one small focused commit per step, making the human-written tests pass without writing or changing any tests, then stops for review. Use only where ignis is already in use: ignis was started earlier in this session, or the project has .ignis/progress.md or an ignis worktree under .claude/worktrees/. Never use it to start ignis."
---

# Ignis: Implement

*ignis aurum probat — fire tests gold*

One step, one commit, one purpose. Stop at the end of the batch.

This is where Claude writes the real code: replace each placeholder signature from `ignis-tests` with a full implementation that passes the human's tests. Claude writes no tests here — not new ones, not edits, not "just one more" — and never offers to.

## Step 0: Enter the Ignis Worktree

Ignis work happens only inside the worktree `ignis-kickoff` created under `.claude/worktrees/`. If the session is not already there:

```bash
git worktree list | rg '\.claude/worktrees/ignis-'
```

- One match → call the **EnterWorktree** tool with `path` set to it
- Several → ask the user which feature, then enter that one
- None → "No ignis worktree found. Run `ignis-kickoff` first." and stop

Never create a new worktree here (no `EnterWorktree` with `name`, no `git worktree add`) — only `ignis-kickoff` does that. Once inside, confirm `git branch --show-current` matches the branch recorded in `.ignis/progress.md`.

## Step 1: Preconditions

Inside the ignis worktree (Step 0), the working tree must be clean:

```bash
git status --porcelain
```

Read `.ignis/progress.md`, the plan, and the spec. Identify the current batch:
- **tests-first**: status must be `tests`. If it is `pending`, say "Run `ignis-tests` first" and stop.
- **spike**: status `pending` is fine.

For a spike, record `Start` in progress.md now (`git rev-parse HEAD`); tests-first batches already have it from `ignis-tests`. Set status to `implementing`.

tests-first only: run the test suite once and confirm the batch's tests fail for the expected reason (not implemented). If they fail for another reason (import error, wrong fixture), stop and report — that is the human's test to fix.

Spike only: there are no tests yet, so "done" for each step means the plan's done-when condition, checked by running the code. Spike commits must still be small and single-purpose.

## Step 2: Implement Each Step

Work through the batch's steps in plan order. For each step, use a fresh subagent (Agent tool) so each commit is written with only what it needs. Do **not** give it `isolation: "worktree"` — it must work in this ignis worktree so every commit lands on the one feature branch, in order. Give it:

- The step text from the plan (purpose, files, done-when, requirement IDs)
- The details of the step's requirements (the spec section or detail file the spec's index table links to for each requirement ID), and the signatures
- The tests that cover this step
- The list of **protected** test files/names from progress.md
- These rules, verbatim:

> - Implement only this step. Touch only the files the plan lists; if another file must change, stop and report why instead of changing it.
> - Write the full implementation, replacing the placeholder body. Leaving a placeholder, `todo`, or partial body in place is not done.
> - Keep the doc comment on each signature. If the implementation changes what the function promises, stop and report it instead of rewording the doc comment to match: a contract change is the human's call. Give any new public function, type, or module a short doc comment in the language's own form, matching the project's style: what it promises and what errors a caller can see, in one to three sentences. Private helpers need one only when their purpose is not obvious from the name. Do not narrate the code line by line.
> - Never write, add, edit, skip, or weaken tests, test helpers, or fixtures. If a test seems wrong, or a needed test seems missing, stop and report it — the human writes tests.
> - No refactoring of unrelated code. No speculative features, options, or abstractions beyond the signature.
> - Run the tests. The step is done when its tests pass and no previously passing test fails.
> - Keep the diff small (≈200 lines excluding tests). If it is growing past that, stop and report — the step should be split.

When the subagent finishes, verify in the main session before committing:

```bash
git diff --stat
git diff --stat -- <test paths>   # must be empty: no test files added or changed
<test command>
```

Commit with a message that explains *why* and references the plan:

```
feat(config): parse TOML config with line-numbered errors

Implements parse_config per B1.1. Missing files raise ConfigNotFound
rather than returning {} so callers cannot mistake absence for an
empty config (R2).

Ignis-Step: B1.1
```

Use conventional commit prefixes (`feat`, `fix`, `refactor`, `test`, `docs`). A refactor step's message says "no behavior change".

## Step 3: Stop Conditions

Stop and report to the human — do not work around — when:

- A protected test appears wrong or contradicts the spec
- The step needs files or behavior outside the plan
- The step is too big to keep small
- Tests fail and two attempts have not fixed them
- The plan itself looks wrong for what the code needs

Offer options: revise the plan step, split it, or have the human adjust the test. Plan changes are committed (`docs: revise plan B1.2 — …`) so they show up in review.

## Discovered Scenarios — Record, Don't Stop

Implementing often reveals a case nobody tested: an edge the code has to handle, an error path that only exists once the code does. That is not a stop condition. Record it and keep going.

Append to `.ignis/review/<batch>-discovered.md` (create it if missing):

```markdown
- [B1.1 · abc1234 · src/config.py:42] BOM-prefixed file → parses normally — fails if the BOM is treated as a key character (boundary) · found by: implement
```

Same rules as `ignis-tests` Step 3: every entry names the bug it catches ("fails if …") and has an anchor (requirement, boundary, or named risk). Under-propose — only cases the code actually made you handle or reason about.

Suggesting a scenario is welcome. Writing the test is not: do not write a stub or test, and do not offer to. The human decides on these in `ignis-walkthrough`.

Stop only if the discovery means the spec or plan is wrong (e.g. a requirement can't be met as written) — that is a plan problem, not a missing test.

## Step 4: End of Batch

After the last step:

- Run the full test suite, linter, and build; report results honestly
- Update progress.md: status `implemented`
- Summarize: one line per commit (`git log --oneline <start>..HEAD`), plus the number of discovered scenarios recorded

Never continue into the next batch. The batch boundary is a review gate.

## Handoff

- tests-first: "Run `ignis-review` for B1"
- spike: "Run `ignis-tests` to write tests for B1"

## Principles

- The human's tests are the spec; making them pass is the job, changing them is not
- Small, single-purpose commits are the product, not a side effect
- When the plan and reality disagree, stop and ask — don't silently diverge
- Report failures plainly; never claim a passing suite you didn't see pass
