---
name: vade-review
description: Use in the vade (human-written code) workflow before merging a feature branch to main to check for blocking issues and get a merge readiness verdict
---

# Vade: Review (Pre-Merge)

*vade mecum — walk with me*

Pre-merge gate. Runs in isolation. Reports honestly.

## Step 1: Check for Unaddressed Prior Feedback

Before reviewing, audit what's open:

```bash
# Count inline comments
rg 'REVIEW:' . 2>/dev/null | wc -l

# List feedback docs
ls .vade/review/ 2>/dev/null
```

Include these counts in the review report. Do not block on them — the human decides whether to address them before merging. Surface them as context, not as a gate.

## Step 2: Identify Scope

```bash
BASE=$(git merge-base origin/main HEAD)
HEAD=$(git rev-parse HEAD)
git diff "$BASE" "$HEAD" --stat
```

Show the human what's in scope (files changed, insertions, deletions) before running checks.

## Step 3: Open a Temporary Worktree

This is an implementation detail — the user does not need to interact with or manage this worktree. It exists solely to run checks against committed code without disturbing the user's uncommitted work.

```bash
mkdir -p .vade/worktrees
WORKTREE_PATH=".vade/worktrees/review-$(date +%s)"
git worktree add "$WORKTREE_PATH" HEAD
```

All subsequent checks run inside `$WORKTREE_PATH`. The working directory is untouched. The worktree is always deleted at Step 6 — do not leave it behind.

## Step 4: Run Checks in Worktree

Read `.vade/project-spec.md` to identify the tech stack, then run the appropriate checks from inside the worktree:

```bash
cd "$WORKTREE_PATH"
```

| Check | Rust | Zig | Python | Go | Node |
|-------|------|-----|--------|----|------|
| Tests | `cargo test` | `zig build test` | `pytest` | `go test ./...` | `npm test` |
| Lint | `cargo clippy` | (none standard) | `ruff check .` | `golint ./...` | `npm run lint` |
| Build | `cargo build` | `zig build` | (n/a) | `go build ./...` | `npm run build` |

If a check is not configured (no test runner, no lint config), report it as NOT CONFIGURED — do not skip silently.

If a check fails, record the failure and continue to the next check. Do not stop early.

## Step 5: Review the Diff

From inside the worktree, read the full diff:

```bash
git diff "$BASE" "$HEAD"
```

Look for:

**BLOCKING — must fix before merge:**
- Logic errors (wrong conditions, off-by-one, incorrect control flow)
- Security issues (injection, auth bypass, sensitive data in logs or responses)
- Incomplete stubs left in: functions with only `pass`, `todo!()`, `// not implemented`, or equivalent — unless they were intentional scaffolding still in progress
- Tests that pass vacuously (always pass regardless of implementation)
- Missing error handling at system boundaries (user input, external APIs, file I/O)

**ADVISORY — should address, human's call:**
- Design concerns that will compound as the codebase grows
- Missing test coverage for important or non-obvious behaviors
- Interfaces that will confuse future callers

**OK:**
- Everything else

## Step 6: Clean Up Worktree

Always clean up, whether or not issues were found. Run from the repo root (not inside the worktree):

```bash
cd -
git worktree remove "$WORKTREE_PATH"
```

## Step 7: Write Report

Create `.vade/review/` if it doesn't exist. Write the report to `.vade/review/YYYYMMDD-HHmm-premerge.md`:

```markdown
# Pre-Merge Review
*Branch: [current branch] → main*
*Scope: [N files changed, M insertions(+), K deletions(-)]*
*Reviewed: [ISO timestamp]*

## Prior Feedback (Unaddressed)
- [N] open REVIEW: comments in source files
- [M] feedback docs in .vade/review/

## Checks
| Check | Result |
|-------|--------|
| Tests | PASS / FAIL ([details]) / NOT CONFIGURED |
| Lint  | PASS / FAIL ([details]) / NOT CONFIGURED |
| Build | PASS / FAIL ([details]) / NOT APPLICABLE |

## BLOCKING

### [file:line] — [issue title]
[One paragraph: what the issue is, why it matters, where to look.]

## ADVISORY

### [file:line] — [issue title]
[One or two sentences.]

---

## Recommendation

**CLEAR TO MERGE** — No blocking issues found.
*or*
**ADVISORY ITEMS** — No blockers. Consider the items above before merging.
*or*
**BLOCKING ISSUES** — [N] issue(s) must be addressed before this is ready to merge.
```

Confirm: "Review written to `.vade/review/YYYYMMDD-HHmm-premerge.md`"

## Principles

- Report honestly — do not soften or omit blocking issues to avoid friction
- ADVISORY items are the human's call; present them clearly without insisting
- Do not make any code changes, in the worktree or the working directory
- If a check fails to run due to missing tooling or misconfiguration, say so explicitly
- The human decides when to merge — the recommendation is advisory, not a lock
