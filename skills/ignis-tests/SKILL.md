---
name: ignis-tests
description: "Ignis workflow step for the next batch's tests: Claude adds placeholder signatures, writes a test brief (each function's contract, its success and failure outcomes, and ranked scenarios) and empty test stubs; the human writes the test bodies; then Claude reviews them for gaps and vacuous assertions. Use only where ignis is already in use: ignis was started earlier in this session, or the project has .ignis/progress.md or an ignis worktree under .claude/worktrees/. Never use it to start ignis. Not for writing or planning tests in other projects."
---

# Ignis: Tests

*ignis aurum probat — fire tests gold*

The human's tests are the spec the agent builds against. This skill proposes what is worth testing, then gets out of the way.

## Who Does What Here

| Claude | Human |
|--------|-------|
| Temporary placeholder signatures for the batch's functions | — |
| Test brief: contract, success and failure outcomes, scenarios each naming the bug it catches | Reads the brief; resolves unspecified outcomes; keeps, cuts, or adds scenarios |
| Empty test stubs (name + scenario doc comment + not-written marker) | **Writes every test body** |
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

The human's tests need something to import and call, and they must fail until the implementation exists. So for each step, add the signature from the plan with a body that only signals "not implemented", using the language's idiom (`raise NotImplementedError`, `todo!()`, `return error.NotImplemented`, `throw new Error("not implemented")`).

Give each one a doc comment in the language's own form (a docstring, `///`, `/** */`), matching the project's existing style if it has one. Take it from the brief's **Contract** (Step 3): one or two sentences on what the function promises, plus the errors a caller can see. Keep it that short; it is the contract, not a restatement of the spec.

Mark the body with a TODO-style comment written as a complete imperative sentence, so it is easy to grep for alongside `TODO` and `FIXME`:

```python
def load_toml(path: str) -> dict:
    """Read a TOML file and return its top-level table.

    Raises ConfigNotFound if the file does not exist, and
    ConfigSyntaxError if it is not valid TOML.
    """
    # PLACEHOLDER: Replace with the implementation in ignis-implement.
    raise NotImplementedError("load_toml")
```

```rust
/// Reads a TOML file and returns its top-level table.
///
/// Returns `ConfigError::NotFound` if the file does not exist, and
/// `ConfigError::Syntax` if it is not valid TOML.
pub fn load_toml(path: &Path) -> Result<Table, ConfigError> {
    // PLACEHOLDER: Replace with the implementation in ignis-implement.
    todo!("load_toml")
}
```

The bodies are **temporary**; the doc comments are not. `ignis-implement` replaces every placeholder body and keeps the doc comment. Tell the user so when you add them: "These are placeholders so your tests have something to fail against. Claude implements them in `ignis-implement`."

The doc comment and the brief's Contract must say the same thing. If the human changes the contract while pruning (Step 4), update both.

Skip this step for spike batches — the code already exists.

## Step 3: Write the Test Brief

The test brief is what the human reads before writing tests: for each function in the batch, what it should do when things go right, what it should do when they go wrong, and which of those cases are worth a test. It is prose for a person, not test code — write it so someone could open it next to their editor and write the tests from it. Use short, complete sentences rather than fragments: "Loading a file that does not exist raises `ConfigNotFound`, and the message names the path" reads better than "missing file → ConfigNotFound". Don't call the coming implementation the "real" one; it is just the implementation.

**Deferred scenarios first.** If `.ignis/progress.md` has a `Deferred scenarios` section, list those entries at the top of the brief; they go through Step 4 alongside the new ones. Do not re-propose them as new scenarios.

Read the plan steps and the signatures, then the spec's requirement index table. Read the details of each requirement the batch's steps name (a section of the spec, or the detail file the table links to); the rest of the spec's details can wait. **Start from those requirement examples** — the typical cases and failure cases the human already agreed to. Those are the expected outcomes; add others only where the signature or contract creates a case the examples don't cover (a branch, a boundary, a resource that can fail).

For each step, the brief has three parts:

1. **Contract** — the signature and one or two sentences on what the function promises: what it returns, what it changes, what it never does. This is the same text as the placeholder's doc comment (Step 2).
2. **Outcomes** — concrete input → result pairs, split into **Succeeds** and **Fails**. For failures, say exactly what the caller sees: which error type, what the message must contain, the exit code, whether partial work is kept. Mark each with its source: a requirement example (`R2`), or `contract` / `boundary` if Claude derived it. If the spec doesn't say what a failure should do, write `unspecified` and flag it — that is a question for the human, not something to guess.
3. **Scenarios** — which outcomes deserve a test, under the rules below.

**Scenario rules.** These exist because AI-proposed test suites are routinely bloated; follow them strictly.

1. **Every scenario is one summary sentence plus the bug it catches**, as "Fails if …". If you cannot name a plausible bug, drop the scenario.
2. **Every scenario has an anchor**: a requirement (`R2`), a boundary or branch in the function's contract, or a named risk (I/O, parsing, concurrency, untrusted input). No anchor, no scenario.
3. **One scenario per equivalence class**, not per value. Several values exercising the same path are one scenario; if the values matter, note "parametrize".
4. **Ceiling as a design signal**: a typical function gets 1–4 MUST scenarios. If one seems to need more than ~5, do not list them all — say "this function may be doing too much" and suggest a split.
5. **List what you are not proposing only when a reader would expect a test for it.** One sentence each, with the reason. List the cases that look test-worthy but aren't ("An empty environment needs no test of its own, because the override scenarios already show unrelated keys survive."). Never list anything rule 6 already excludes — the library's own behavior (value types, grammar, encodings), getters, private helpers — because nobody expects those tests. If nothing qualifies, leave NOT PROPOSING out of that step.
6. **Exclusions** — never propose: tests of language/stdlib/framework/library behavior; trivial getters or constructors; private helpers already exercised through the public API; mock-interaction tests with no behavior behind them; duplicate happy paths.
7. **Under-propose.** The human can add; pruning a long list is the failure mode this skill exists to prevent. The gap review in Step 6 is the safety net.
8. **Rank by what a miss would cost.** The human's time writing tests is the scarce resource. Order MUST scenarios so the ones whose bug would do the most damage, or is most likely, come first. Failure paths usually rank high: they are where code most often does something quietly wrong.

Scenarios are grouped as **MUST** (test these), **RECOMMENDED** (worth a test if time allows), and **NOT PROPOSING**.

Format:

```markdown
# Test brief: B1 — config loading

## B1.1 `parse_config(path: str) -> dict`

**Contract.** Reads a TOML file and returns its top-level table as a dict.
It never returns a partial result; any problem raises a `ConfigError`.

**Succeeds**
- A file containing `[server] port = 8080` returns `{"server": {"port": 8080}}`. (R1)
- An empty file returns `{}`. (boundary)

**Fails**
- A path that does not exist raises `ConfigNotFound`, and the message contains the path. (R2)
- Invalid TOML on line 3 raises `ConfigSyntaxError`, and the message contains `line 3`. (R3)
- An unreadable file is **unspecified**. Should it raise `ConfigNotFound` or its own error?

**Scenarios**

MUST
1. Loading a missing file raises `ConfigNotFound` naming the path.
   Fails if the function silently returns `{}`. (R2)
2. Loading invalid TOML raises `ConfigSyntaxError` naming the line.
   Fails if the error is a generic parse failure with no location. (R3)

RECOMMENDED
- Loading a file whose top level is not a table raises `ConfigSyntaxError`.
  Fails if the function returns a non-dict that callers then index into. (contract)

NOT PROPOSING
- A file with a `.conf` extension needs no test, because the extension is never checked.
```

Always write the brief to `.ignis/review/YYYYMMDD-HHmm-<batch>-brief.md`, and give the user that path. If the brief is short (one or two functions), also show it in the message. If it is longer, the message gives the path, the number of MUST scenarios per function, and the unspecified outcomes as questions, so the user can answer those before opening the file. Ask about every `unspecified` outcome before writing stubs; the answer goes in that requirement's details in the spec (commit it with the tests in Step 7) as well as the brief.

## Step 4: Human Prunes — Stop and Wait

Ask the user to keep, cut, or add scenarios. **Stop here and wait for their answer.** Do not write any test file until they reply.

Then write **test stubs** for the kept scenarios, and nothing more. A test stub is:

- A test whose name describes the behavior ("missing file raises ConfigNotFound")
- A doc comment with the scenario sentence and its "Fails if …" line from the brief, with the anchor. Use the language's doc-comment form for tests; where tests cannot take one (Zig `test` blocks), use an ordinary comment above the body. It stays when the human writes the body, so the test says what it guards without the brief open.
- A body that is **only** an explicit not-written marker, so an unwritten test can never pass silently:

```python
def test_missing_file_raises_config_not_found():
    """Loading a missing file raises ConfigNotFound naming the path.

    Fails if the function silently returns {}. (R2)
    """
    pytest.fail("not written yet — human writes this test")
```

```rust
/// Loading a missing file returns `ConfigError::NotFound` naming the path.
///
/// Fails if the function silently returns an empty table. (R2)
#[test]
fn missing_file_raises_config_not_found() {
    todo!("not written yet — human writes this test");
}
```

```zig
test "missing file raises ConfigNotFound" {
    // Loading a missing file returns error.ConfigNotFound naming the path.
    // Fails if the function silently returns an empty table. (R2)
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

- tests-first: "Run `ignis-implement` — Claude replaces the placeholders with an implementation that passes these tests"
- spike: "Run `ignis-review` for B1"

## Principles

- Claude records scenarios and writes empty stubs; the human writes tests
- Never offer to write tests; write one only when explicitly asked
- Fewer, sharper tests; every test earns its place by naming a bug
- A test that cannot fail is worse than no test — and an unwritten test must never pass
