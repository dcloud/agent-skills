---
name: ignis-kickoff
description: "Starts the ignis workflow, in which Claude writes the code in small reviewable batches and the human writes the tests and owns the spec. Use only when the user names ignis (or /ignis-kickoff), or says yes after Claude suggests it. When a request merely sounds like a fit (the user wants Claude to build something but to review small commits and write the tests), suggest ignis in one sentence and wait for an answer; never start it unasked. Interviews the user about requirements, writes a spec with an index table of requirements and success and failure examples for each, and sets up a worktree; ignis-plan comes next."
---

# Ignis: Kickoff

*ignis aurum probat — fire tests gold*

Claude writes the code. The human writes the tests and owns the spec and the merge. This skill produces the spec — the contract everything else is built, tested, and reviewed against. Getting it right is the highest-leverage part of the workflow: one vague requirement becomes a batch of wrong code, or a gap nobody tests.

## The Ignis Workflow

```
ignis-kickoff → ignis-plan → [ for each batch: ignis-tests → ignis-implement → ignis-review → ignis-walkthrough ] → merge
```

## Who Does What

| | Claude | Human |
|---|--------|-------|
| **Spec** (`ignis-kickoff`) | Reads the code, asks questions, drafts the spec | Answers, decides, approves |
| **Plan** (`ignis-plan`) | Proposes batches and steps | Approves the outline, then the steps |
| **Tests** (`ignis-tests`) | Placeholder signatures; a test brief of outcomes and scenarios; empty test stubs; gap review | **Writes the test bodies**; keeps/cuts scenarios |
| **Code** (`ignis-implement`) | **Writes all the implementation**, one small commit per step | — |
| **Agent review** (`ignis-review`) | Independent review; fixes blockers as `fixup!` commits | — |
| **Human review** (`ignis-walkthrough`) | Presents each commit, applies requested changes | Accepts or requests changes, decides on merge |

Claude never offers to write tests; it writes one only when the human explicitly asks for that specific test.

**Explain the order of work at the start**, in two or three sentences, because it surprises people: for each batch, Claude first adds placeholder signatures (bodies that only raise "not implemented") and a test brief; the human writes tests that fail against those placeholders; then Claude writes the implementation that makes them pass. Spike batches, chosen in `ignis-plan`, implement first and test after.

## Detect Mode

```bash
ls .ignis/project-spec.md 2>/dev/null
```

- **Not found** → New project: Steps 1–4, then 5–7
- **Found** → Feature: read the project spec (do not re-ask settled decisions), then Steps 1, 3, 4, 5–7

## Step 1: Understand Before Asking

Questions are only as good as what Claude knows when it asks them.

- **Feature mode:** explore the code the feature touches before the first question — entry points, the modules it will change, existing error-handling conventions, existing tests. Note anything that bears on the request (e.g. "the loader swallows timeouts as success").
- **New project:** read anything the user pointed to (notes, sample data, a similar tool).

Open with a short echo (≤ 150 words): what you understand they want, what the code shows that matters, and then **one** open question.

## Step 2: Tech Stack (New Project Only)

Ask explicitly; never assume. Offer known preferences as suggestions only: language, framework/runtime, dependency philosophy (batteries-included / curated / minimal), package manager, build system, test runner, linter, and mutation testing tool ("none" is valid). These can be one grouped question with a recommended answer for each.

## Step 3: Requirements Interview

The goal is a spec with no unanswered question that would change what gets built or tested. Ask one question per message.

**Until the *why* is clear, ask open questions with no suggested answers.** Offering options this early steers the user toward Claude's guesses. Once goal, users, and the main behaviors are understood, switch to **recommended-answer questions**:

> **Q:** When a link times out, should it be retried? *Why it matters:* timeouts are the most common transient failure, and retrying changes how long a run takes.
> **Recommended:** retry once, then report as broken.

A recommended answer turns most questions into a one-word reply. Never ask what the code or earlier answers already settle — state it as an assumption instead.

A recommendation is a guess, and users often accept guesses they shouldn't. Base each one on what the user has already said, not on what is typical. If something they said makes a default doubtful (they mentioned flaky mounts, so "rescan from scratch on failure" is suspect), say so in the question instead of recommending it. When you have no basis for a recommendation, ask without one. Do not argue against the user's stated choice from your own speculation; if you suspect a problem with it, ask a question that would confirm or rule out the problem ("Do copies between drives keep their original modification time?").

**Coverage checklist.** Keep this privately and mark each item clear / partial / missing as answers come in. Pick the next question from whatever is missing or partial and would most change the code or the tests if guessed wrong.

| Area | What "clear" means |
|------|--------------------|
| Goal & users | Who calls it, and why; what success looks like |
| Non-goals | What it deliberately won't do |
| Inputs | Shapes, sizes, encodings, where they come from, which are untrusted |
| Outputs | Format, destination, ordering, exit codes / return values |
| Failures | What each kind of bad input or failed dependency does: error, skip, retry, partial result |
| Boundaries | Empty, one, huge, duplicate, missing, malformed |
| State & side effects | What is written, deleted, or changed; idempotence; what happens if interrupted |
| Integration | Existing behavior that must not change; callers and compatibility |
| Limits | Performance, time budget, security, platform |

**When to stop.** Before drafting, walk the checklist once more: every row must be either clear or deliberately turned into an assumption. A row you never asked about is not an assumption — it is a gap. Outputs are the easiest to miss, because the user's picture of the result (a report file, a log, a summary format) often goes unsaid. Stop when nothing high-impact is missing or partial — typically 5–10 questions for a feature, more for a new project. If you pass about 10, check in: "I have a few more on X — keep going, or should I mark them as assumptions?" Low-impact gaps become assumptions, not questions.

**Record every exchange.** Keep a running Clarifications log (question → answer). Answers that change the user's earlier picture go into the requirements, not just the log.

## Step 4: Draft the Spec and Get Approval

**Include what changes behavior or a test, and nothing else.** A long spec is fine when the project needs one, but every line should earn its place. Fold minor details into the requirement they belong to rather than giving them their own requirement. Leave out assumptions about presentation trivia (units, ordering of output lines, the command's name) unless the user would care or a test depends on them.

**Write in short, complete sentences.** "A missing input file prints an error and exits with code 2" is better than "missing file → exit 2".

**Requirements are an index table, then one detail section per requirement.** The table lets a person see the whole feature at a glance, and lets a later skill find the requirements a task touches without reading all of them. Each row has the ID, the requirement in one sentence, the components it touches (names from the Architecture section), and a link to its details.

Each detail section has the behavior in a sentence or two, then **Succeeds** and **Fails** lists of concrete cases with real-looking values and exact errors or exit codes. These examples are what `ignis-tests` builds its test brief from. End the section with the assumptions and clarifications that bear on it (`Related: A2, A4`), so a reader of one requirement sees the decisions behind it.

Every requirement gets at least one succeeding case and at least one failing case. If you can't write a failing case, ask whether one exists — that is often the most valuable question in the interview. If a requirement genuinely cannot fail (a pure ordering rule, say), write one sentence saying why instead.

**Where the details go.** With up to about five requirements, put the detail sections in the spec under the table, as `### R1: title`, and link the table to those headings. With more, give each requirement its own file next to the spec, and keep the main spec as the index:

| Spec | Detail files |
|------|--------------|
| `.ignis/project-spec.md` | `.ignis/project-spec/r1-<slug>.md`, `r2-<slug>.md`, … |
| `.ignis/features/YYYYMMDD-<name>.md` | `.ignis/features/YYYYMMDD-<name>/r1-<slug>.md`, … |

When the details are split out, the Clarifications log moves to `clarifications.md` in the same folder, and the main spec's Clarifications section is one line linking to it. The Assumptions stay in the main spec, because the user reviews them first. Number the clarifications (Q1, Q2, …) so a `Related:` line can cite them.

Requirement IDs are permanent once the plan uses them: never renumber, and never reuse the ID of a dropped requirement. In a feature spec, IDs are local to that feature.

Spec template (main file):

```markdown
# [Name]

## Goal
## Non-Goals
## Requirements

| ID | Requirement | Touches | Details |
|----|-------------|---------|---------|
| R1 | Broken links are reported with their HTTP status. | checker, cli | [R1](#r1-broken-links-are-reported-with-their-http-status) |
| R2 | Timeouts and server errors are retried before a link counts as broken. | checker | [R2](#r2-timeouts-and-server-errors-are-retried) |

### R1: Broken links are reported with their HTTP status

A link is broken when its final response is 4xx or 5xx, or no response arrives.
Each broken link is printed as one line on stdout.

**Succeeds**
- A link that returns 200 is not listed.
- A link that returns 404 prints `BROKEN 404 https://gone.example`.

**Fails**
- A refused connection prints `BROKEN conn-error https://refused.example`, and the run continues.
- A malformed URL prints `INVALID <url>` on stderr, the run continues, and the exit code is 2.

Related: A1

### R2: Timeouts and server errors are retried
…

## Tech Stack            <!-- project spec only -->
- Language / Framework / Dependency philosophy / Package manager
- Test runner / Linter / Mutation testing: [tool or "none"]
## Architecture          <!-- brief: components + data flow; names used in the Touches column -->
## Success Criteria
## Assumptions
<!-- gaps Claude filled without asking that would change behavior or a test -->
- **A1:** …
## Clarifications
<!-- the interview, in order, numbered; question and answer on separate lines -->
**Q1:** Should a link that times out be retried?
**A:** Yes, retry it, and report it as broken if every attempt times out.
```

When the details are split out, the table's Details column links to the files (`[R1](project-spec/r1-report-broken-links.md)`), the main spec has no `### R` sections, and each detail file looks like this:

```markdown
# R1: Broken links are reported with their HTTP status

Spec: [project spec](../project-spec.md)  ·  Touches: checker, cli

A link is broken when …

**Succeeds**
- …

**Fails**
- …

Related: A1, Q3 (see the spec's Assumptions and clarifications.md)
```

Show the spec. Point the user to the **Assumptions** first — those are the decisions they haven't made yet. Iterate until they approve. No open questions may remain; an unresolved item is either asked or written down as an assumption.

## Step 5: Prepare the Main Checkout

Ignis uses Claude Code's native worktrees under `.claude/worktrees/`. Before creating one:

1. **Git repo with a commit.** New project in an empty directory: `git init`, then make an initial commit on `main` (a `.gitignore` is a good first commit). A worktree cannot branch from a repo with no commits.
2. **Ignore the worktrees directory.** Ensure the main checkout's `.gitignore` contains `.claude/worktrees/`. If missing, show the one-line change and commit it on `main` (`chore: ignore .claude/worktrees`) — the only commit ignis makes outside the feature branch. If the user prefers not to touch `.gitignore`, add the line to `.git/info/exclude` instead.
3. **Base branch.** New worktrees branch from the remote's default branch, or from local `HEAD` if there is no remote. If local `main` has commits not on `origin/main` (`git rev-list --count origin/main..main`), warn that the worktree will not include them, and offer: push first, or continue anyway.

## Step 6: Enter the Worktree

Use the **EnterWorktree** tool with `name: "ignis-<name>"`. This creates `.claude/worktrees/ignis-<name>/` on branch `worktree-ignis-<name>` and moves the session into it. Every file from here on is written inside the worktree. Do not use `git worktree add` directly — the native tool handles `.worktreeinclude`, session tracking, and re-entry.

Tell the user:
- The worktree path, so they can open it in their editor to write tests
- **When this session ends, Claude Code asks whether to keep or remove the worktree. Choose Keep.** Remove deletes the branch and all unmerged work.
- Later ignis skills, in any session started from the main checkout, re-enter this worktree automatically. `claude --worktree ignis-<name>` also opens it directly.

## Step 7: Bootstrap, Write, Commit

**New projects only:** identify the stack's canonical bootstrap command (`cargo new`, `uv init`, `go mod init`, `npm create vite@latest`, `mix new`, …). Show it and wait for approval. Never hand-craft what a bootstrap command would create. If it fails, stop and report.

Ensure `.gitignore` contains:

```
.ignis/review/
.ignis/progress.md
```

Do not ignore `.ignis/` itself — the spec and plan are committed so they are reviewable.

Create `.ignis/progress.md` with the branch base (`git rev-parse HEAD`, recorded before committing):

```markdown
# Progress: [name]
Spec: [spec path]
Plan: (written by ignis-plan)
Worktree: .claude/worktrees/ignis-[name]  ·  Branch: worktree-ignis-[name]
Branch base: [sha]
```

Commit the spec, its detail files and `clarifications.md` if any, `.gitignore`, and bootstrap output as the branch's first commit:

```
docs: ignis spec for <name>

Ignis-Step: B0
```

## Handoff

- One line: number of requirements, number of assumptions the user accepted
- Say: "Run `ignis-plan` to break this into batches and steps."
- Say that ignis is now active for this project: in this worktree, later steps such as "plan the batches" or "let's do B1's tests" use the ignis skills without the user naming them, in this session and later ones.

## Principles

- Read before asking; ask only what the code and earlier answers don't settle
- Open questions until the why is clear; recommended answers after
- Every requirement has a succeeding case and a failing case
- The spec is as long as the project needs and no longer; the index table keeps a long one navigable
- Guesses are written down as assumptions, never made silently
- Every tech and scope decision belongs to the user
