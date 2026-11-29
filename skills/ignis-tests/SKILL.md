---
name: ignis-tests
description: Use in the ignis workflow to plan tests for the next batch; proposes a lean, justified list of test scenarios and stubs, the human writes the tests, then Claude reviews them for gaps and vacuous assertions
---

# Ignis: Tests

*ignis aurum probat — fire tests gold*

The human's tests are the spec the agent builds against. This skill proposes what is worth testing, then gets out of the way.

## Step 0: Enter the Ignis Worktree

Ignis work happens only inside the worktree `ignis-kickoff` created under `.claude/worktrees/`. If the session is not already there:

```bash
git worktree list | rg '\.claude/worktrees/ignis-'
```

- One match → call the **EnterWorktree** tool with `path` set to it
- Several → ask the user which feature, then enter that one
- None → "No ignis worktree found. Run `ignis-kickoff` first." and stop

Never create a new worktree here (no `EnterWorktree` with `name`, no `git worktree add`) — only `ignis-kickoff` does that. Once inside, confirm `git branch --show-current` matches the branch recorded in `.ignis/progress.md`.

## Step 1: Locate the Batch

Read `.ignis/progress.md` and the plan. The target is the first batch that is either tests-first with status `pending`, or a spike with status `implemented`. If unclear, ask which batch.

For a tests-first batch, record `Start` in progress.md now (`git rev-parse HEAD`), before any batch commits.

Confirm the working tree is clean (`git status --porcelain`). If not, ask the user to commit or stash first.

## Step 2: Source Stubs (tests-first batches)

For each step, add the signature from the plan with no implementation body, using the language's idiom (`...`, `todo!()`, `return error.NotImplemented`, `throw new Error("not implemented")`). Skip for spike batches — the code already exists.

## Step 3: Propose Scenarios

Read the spec, the plan steps, and the signatures. Then propose scenarios under these rules. **These rules exist because AI-proposed test suites are routinely bloated; follow them strictly.**

1. **Every scenario names the bug it catches**, as "fails if …". If you cannot name a plausible bug, drop the scenario.
2. **Every scenario has an anchor**: a requirement (`R2`), a boundary or branch in the function's contract, or a named risk (I/O, parsing, concurrency, untrusted input). No anchor, no scenario.
3. **One scenario per equivalence class**, not per value. Several values exercising the same path are one scenario; if the values matter, note "parametrize".
4. **Ceiling as a design signal**: a typical function gets 1–4 MUST scenarios. If one seems to need more than ~5, do not list them all — say "this function may be doing too much" and suggest a split.
5. **List what you are not proposing**, one line each, with the reason ("covered by …", "library behavior").
6. **Exclusions** — never propose: tests of language/stdlib/framework/library behavior; trivial getters or constructors; private helpers already exercised through the public API; mock-interaction tests with no behavior behind them; duplicate happy paths.
7. **Under-propose.** The human can add; pruning a long list is the failure mode this skill exists to prevent. The gap review in Step 6 is the safety net.

Format:

```markdown
### B1.1 `parse_config(path) -> dict`
MUST
- missing file → raises ConfigNotFound    — fails if it silently returns {} (R2)
- invalid TOML → error names the line      — fails if error is a generic parse failure (R3)
WORTH IT
- empty file → returns {}                  — fails if it raises (boundary)
NOT PROPOSING
- full TOML grammar coverage: tomllib's job
- non-.toml extensions: same path as invalid TOML
```

Write this to `.ignis/review/YYYYMMDD-HHmm-<batch>-scenarios.md` and show it.

## Step 4: Human Prunes and Assigns

Ask the user to mark each scenario: **keep (I write)**, **delegate (agent writes)**, or **cut**. Delegate suits mechanical cases (table-driven input/output). Invite additions.

Then generate **test stubs** for kept and delegated scenarios: named tests with empty bodies whose names describe behavior. Write delegated tests fully. Commit nothing yet.

Tell the user: "Write the tests marked 'keep', then tell me when you're done."

## Step 5: Run Tests Against Stubs

When the user is done:

- **tests-first**: every new test should **fail**, and fail because the code is not implemented (NotImplemented / todo / stub error). A test that passes against a stub is vacuous — flag it as BLOCKING.
- **spike**: tests should pass against the existing code. For each, ask: would this fail if the implementation were wrong? If the test was written by reading the code, it may just restate it — check it against the spec, not the code.

## Step 6: Gap Review

Review the tests the human wrote and the delegated ones against the scenario list and the spec:

- **BLOCKING**: assertion that cannot fail; test exercises only mocks; test passes against a stub; MUST scenario missing with no note
- **ADVISORY**: an edge case worth adding (state the bug it catches — same rule as Step 3); assertions too loose to catch the stated bug
- **NOTE**: naming, duplication, parametrize opportunity

Keep it short. Do not re-propose scenarios the user cut. Invite pushback: "Disagree with any of these? Tell me which and why."

The human decides what to change. Do not edit tests the human wrote; suggest the change and let them make it.

## Step 7: Commit

When the user is satisfied, commit as up to three commits (skip empty ones):

```
scaffold: B1 source stubs              Ignis-Step: B1.stubs
test: B1 human-written tests           Ignis-Step: B1.tests
test: B1 delegated tests               Ignis-Step: B1.tests
```

Record the human-written test files and test names in `.ignis/progress.md` under the batch as **protected** — `ignis-implement` may not modify them. Set the batch status to `tests`.

## Handoff

- tests-first: "Run `ignis-implement` to implement B1 against these tests"
- spike: "Run `ignis-review` for B1"

## Principles

- Fewer, sharper tests; every test earns its place by naming a bug
- The human's tests are the spec; Claude never edits them
- A test that cannot fail is worse than no test
