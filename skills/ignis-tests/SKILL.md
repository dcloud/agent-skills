---
name: ignis-tests
description: Use in the ignis workflow to plan tests for the next batch; Claude records a lean, justified list of test scenarios and writes empty test stubs, the human writes the test bodies, then Claude reviews them for gaps and vacuous assertions
---

# Ignis: Tests

*ignis aurum probat — fire tests gold*

The human's tests are the spec the agent builds against. This skill proposes what is worth testing, then gets out of the way.

## Who Does What Here

| Claude | Human |
|--------|-------|
| Temporary placeholder signatures for the batch's functions | — |
| Test scenarios, each naming the bug it catches | Keeps, cuts, or adds scenarios |
| Empty test stubs (name + scenario comment + not-written marker) | **Writes every test body** |
| Gap review of the finished tests | Decides what to change, and changes it |

**Suggesting scenarios is Claude's job; writing tests is not.** **Claude never writes test bodies on its own initiative, and never offers to.** Do not ask "want me to write these?", do not suggest delegating, do not fill in a stub "to get started". If the human explicitly asks Claude to write a specific test, do it — that test is then recorded as agent-written (Step 7).

Real implementation is not written here. It comes next, in `ignis-implement`.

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

## Step 2: Temporary Placeholder Signatures (tests-first batches)

The human's tests need something to import and call, and they must fail until the real code exists. So for each step, add the signature from the plan with a body that only signals "not implemented", using the language's idiom (`raise NotImplementedError`, `todo!()`, `return error.NotImplemented`, `throw new Error("not implemented")`).

These are **temporary**. `ignis-implement` replaces every placeholder body with the real implementation. Tell the user so when you add them: "These are placeholders so your tests have something to fail against — Claude implements them in `ignis-implement`."

Skip this step for spike batches — the code already exists.

## Step 3: Propose Scenarios

**Deferred scenarios first.** If `.ignis/progress.md` has a `Deferred scenarios` section, show those entries before proposing anything new; they go through Step 4 alongside the new ones. Do not re-propose them as new scenarios.

Read the spec, the plan steps, and the signatures. Then propose scenarios under these rules. **These rules exist because AI-proposed test suites are routinely bloated; follow them strictly.**

1. **Every scenario names the bug it catches**, as "fails if …". If you cannot name a plausible bug, drop the scenario.
2. **Every scenario has an anchor**: a requirement (`R2`), a boundary or branch in the function's contract, or a named risk (I/O, parsing, concurrency, untrusted input). No anchor, no scenario.
3. **One scenario per equivalence class**, not per value. Several values exercising the same path are one scenario; if the values matter, note "parametrize".
4. **Ceiling as a design signal**: a typical function gets 1–4 MUST scenarios. If one seems to need more than ~5, do not list them all — say "this function may be doing too much" and suggest a split.
5. **List what you are not proposing**, one line each, with the reason ("covered by …", "library behavior").
6. **Exclusions** — never propose: tests of language/stdlib/framework/library behavior; trivial getters or constructors; private helpers already exercised through the public API; mock-interaction tests with no behavior behind them; duplicate happy paths.
7. **Under-propose.** The human can add; pruning a long list is the failure mode this skill exists to prevent. The gap review in Step 6 is the safety net.

Scenarios are prose, not test code. Format:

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

## Step 4: Human Prunes — Stop and Wait

Ask the user to keep, cut, or add scenarios. **Stop here and wait for their answer.** Do not write any test file until they reply.

Then write **test stubs** for the kept scenarios, and nothing more. A test stub is:

- A test whose name describes the behavior ("missing file raises ConfigNotFound")
- A comment with the scenario and its "fails if …" line
- A body that is **only** an explicit not-written marker, so an unwritten test can never pass silently:

```python
def test_missing_file_raises_config_not_found():
    # Scenario: missing file → raises ConfigNotFound
    # Fails if: it silently returns {} (R2)
    pytest.fail("not written yet — human writes this test")
```

```rust
#[test]
fn missing_file_raises_config_not_found() {
    // Scenario: missing file → raises ConfigNotFound
    // Fails if: it silently returns {} (R2)
    todo!("not written yet — human writes this test");
}
```

```zig
test "missing file raises ConfigNotFound" {
    // Scenario: missing file → raises ConfigNotFound
    // Fails if: it silently returns {} (R2)
    return error.SkipZigTest; // not written yet — human writes this test
}
```

No setup, fixtures, arrange/act/assert, or example values in the stub — those are the test.

Tell the user where the stubs are and say: "Write the test bodies, then tell me when you're done." Commit nothing yet.

If the user asks you to write a specific test, write that one. Do not take it as permission to write others.

## Step 5: Run Tests Against Placeholders

When the user is done:

- **Unwritten stubs**: any test still holding its not-written marker is listed back to the user — write it, cut it, or leave it for later. Never fill one in yourself.
- **tests-first**: every written test should **fail**, and fail because the code is not implemented (NotImplementedError / todo / stub error). A test that passes against a placeholder is vacuous — flag it as BLOCKING.
- **spike**: tests should pass against the existing code. For each, ask: would this fail if the implementation were wrong? If the test was written by reading the code, it may just restate it — check it against the spec, not the code.

## Step 6: Gap Review

Review the tests against the scenario list and the spec:

- **BLOCKING**: assertion that cannot fail; test exercises only mocks; test passes against a placeholder; MUST scenario missing with no note
- **ADVISORY**: an edge case worth adding (state the bug it catches — same rule as Step 3); assertions too loose to catch the stated bug
- **NOTE**: naming, duplication, parametrize opportunity

Keep it short. Do not re-propose scenarios the user cut. Invite pushback: "Disagree with any of these? Tell me which and why."

Describe each finding; do not write the fix. The human decides what to change and makes the change. Do not edit tests the human wrote.

## Step 7: Commit

When the user is satisfied, commit as up to three commits (skip empty ones):

```
scaffold: B1 placeholder signatures      Ignis-Step: B1.stubs
test: B1 human-written tests             Ignis-Step: B1.tests
test: B1 agent-written tests (on request) Ignis-Step: B1.tests
```

The third commit exists only for tests the human explicitly asked Claude to write; keeping them separate makes them easy to scrutinize in the walkthrough.

Record every test file and test name from this batch in `.ignis/progress.md` under the batch as **protected** — `ignis-implement` may not touch them. Remove any deferred scenarios the human kept or cut from the `Deferred scenarios` section. Set the batch status to `tests`.

## Handoff

- tests-first: "Run `ignis-implement` — Claude replaces the placeholders with real code that passes these tests"
- spike: "Run `ignis-review` for B1"

## Principles

- Claude records scenarios and writes empty stubs; the human writes tests
- Never offer to write tests; write one only when explicitly asked
- Fewer, sharper tests; every test earns its place by naming a bug
- A test that cannot fail is worse than no test — and an unwritten test must never pass
