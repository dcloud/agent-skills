---
name: ignis-review
description: "Ignis workflow step after a batch is implemented: an independent reviewer agent checks each commit against the plan, runs tests, lint, and optional mutation testing, and fixes blocking issues as fixup commits before human review. Use only where ignis is already in use: ignis was started earlier in this session, or the project has .ignis/progress.md or an ignis worktree under .claude/worktrees/. Never use it to start ignis."
---

# Ignis: Review (Agent)

*ignis aurum probat — fire tests gold*

A second pair of eyes that did not write the code. Its job is to make the human's walkthrough faster and more focused, not to replace it.

## Step 0: Enter the Ignis Worktree

Ignis work happens only inside the worktree `ignis-kickoff` created under `.claude/worktrees/`. If the session is not already there:

```bash
git worktree list | rg '\.claude/worktrees/ignis-'
```

- One match → call the **EnterWorktree** tool with `path` set to it
- Several → ask the user which feature, then enter that one
- None → "No ignis worktree found. Run `ignis-kickoff` first." and stop

Never create a new worktree here (no `EnterWorktree` with `name`, no `git worktree add`) — only `ignis-kickoff` does that. Once inside, confirm `git branch --show-current` matches the branch recorded in `.ignis/progress.md`.

## Step 1: Scope

Inside the ignis worktree (Step 0), with a clean working tree. Reviewer and fixer subagents work in this same worktree — never with `isolation: "worktree"`.

```bash
START=<batch start from .ignis/progress.md>
git log --oneline "$START"..HEAD
git diff "$START"..HEAD --stat
```

Show the user the commits in scope.

## Step 2: Mechanical Checks

Read the tech stack from the spec and run:

| Check | Notes |
|-------|-------|
| Tests | Full suite |
| Lint | Configured linter |
| Build | If applicable |
| Mutation testing | Only if the spec names a tool. Scope it to the files changed in this batch — full-project runs are slow. Report surviving mutants by file:line. |
| Tests untouched by implementation | `git log --format='%h %s' "$START"..HEAD -- <test paths>` must list only the batch's `test:` commits — any implementation or fixup commit that adds or changes a test is BLOCKING |

Report anything unconfigured as NOT CONFIGURED; never skip silently. Continue past failures to collect all results.

## Step 3: Per-Commit Review

Use a fresh reviewer subagent (Agent tool) that has not seen the implementation conversation. Give it the spec (its index table, Assumptions, and the details of every requirement this batch's steps name), the plan for this batch, the protected test list, and the commit range. For each commit (`git show <sha>`), it checks:

**BLOCKING**
- Logic errors, off-by-one, wrong control flow
- Security issues (injection, auth bypass, secrets in logs/output)
- Missing error handling at system boundaries (input, I/O, external APIs)
- Leftover placeholder bodies in source code (`...`, `todo!()`, `NotImplemented`) in a step marked done — the implementation is Claude's job and must be complete
- Commit does something its plan step does not describe (scope creep), or mixes refactor with behavior change
- Tests added or changed by an implementation or fixup commit (only the human writes tests)
- Surviving mutants on a MUST scenario's code path (the tests don't actually pin the behavior)

**ADVISORY**
- Design concerns that will compound
- Commit message that doesn't explain why, or misstates what changed
- A public function, type, or module with no doc comment, or one whose doc comment no longer matches what the code does (if the code is right and the doc is stale, it is ADVISORY; if the code breaks the documented contract, it is BLOCKING as a logic error)

**NOTE**
- Naming, minor clarity

**DISCOVERED SCENARIOS** — behavior the code has (or the spec requires) that no test covers. These are not findings to fix; append each to `.ignis/review/<batch>-discovered.md` in the same format `ignis-implement` uses, with `found by: review`. Same rules: names the bug it catches, has an anchor, under-propose. Skip any already on the list. Surviving mutants that point at an untested behavior (not a MUST path) belong here too.

Only report findings it is confident about; say "may be missing context" when unsure.

## Step 4: Fix Blocking Issues as Fixups

For each BLOCKING finding, have a separate fixer subagent (not the reviewer) make the smallest fix, then commit it as a fixup of the commit it corrects:

```bash
git commit --fixup=<sha>
```

Rules for fixes: same as `ignis-implement` (no writing or editing tests, stay in scope). If a fix requires a test change or a plan change, do not fix — leave it as BLOCKING for the human. Missing test coverage goes on the discovered-scenarios list, never as a test Claude writes, and never with an offer to write one.

Re-run tests after fixups. Re-review only the fixup commits. Do not autosquash — the human sees fixups in the walkthrough.

ADVISORY and NOTE items are not fixed. They go to the human.

## Step 5: Report

Write `.ignis/review/YYYYMMDD-HHmm-<batch>-agent.md`:

```markdown
# Agent Review: B1 — [theme]
*Range: <start>..<head> · N commits · [timestamp]*

## Checks
| Check | Result |
|-------|--------|
| Tests | PASS / FAIL (details) |
| Lint | … |
| Build | … |
| Mutation | N killed / M survived (list) / NOT CONFIGURED |
| Tests untouched by implementation | YES / NO (commits that touched tests) |

## Per Commit
### abc1234 B1.1 feat(config): parse TOML config…
- Fixed: [finding] → fixup def5678
- ADVISORY: [file:line] …
- Look closely at: [the one or two places a human should focus]

## Unresolved BLOCKING
- [anything that needs a human decision]

## Discovered Scenarios
- N total (M from implement, K from review) — see `.ignis/review/<batch>-discovered.md`
```

The "Look closely at" line matters most — it is what `ignis-walkthrough` leads with.

Update progress.md: status `agent-reviewed`.

## Handoff

"Agent review written to `.ignis/review/…`. Run `ignis-walkthrough` to review B1."

## Principles

- Independence: reviewer and implementer are different agents
- Report honestly; never soften a blocker to keep momentum
- Fix only what is clearly wrong and in scope; everything else is the human's call
- Fixups stay visible until the human has seen them
