---
name: ignis-walkthrough
description: "Ignis workflow step when a batch has been agent-reviewed and the human is ready to review it: walks through the batch commit by commit with diffs, collects accept or change decisions, folds in fixups, and shows range-diffs after revisions. Use only where ignis is already in use: ignis was started earlier in this session, or the project has .ignis/progress.md or an ignis worktree under .claude/worktrees/. Never use it to start ignis."
---

# Ignis: Walkthrough (Human Review)

*ignis aurum probat — fire tests gold*

The human reviews every commit. This skill makes that fast: one commit at a time, focused on what matters, with the evidence at hand.

## Step 0: Enter the Ignis Worktree

Ignis work happens only inside the worktree `ignis-kickoff` created under `.claude/worktrees/`. If the session is not already there:

```bash
git worktree list | rg '\.claude/worktrees/ignis-'
```

- One match → call the **EnterWorktree** tool with `path` set to it
- Several → ask the user which feature, then enter that one
- None → "No ignis worktree found. Run `ignis-kickoff` first." and stop

Never create a new worktree here (no `EnterWorktree` with `name`, no `git worktree add`) — only `ignis-kickoff` does that. Once inside, confirm `git branch --show-current` matches the branch recorded in `.ignis/progress.md`.

## Step 1: Orient

Inside the ignis worktree (Step 0), read `.ignis/progress.md`, the plan, and the latest agent review for the batch.

```bash
START=<batch start>
git log --oneline "$START"..HEAD
```

Give a short overview: batch theme, number of commits, check results, any unresolved BLOCKING items from the agent review. Set status `in-walkthrough`.

Suggest the user also open the range in their own tool if they prefer (`git log -p "$START"..HEAD`, `tig`, their editor's git view). The walkthrough works alongside that.

## Step 2: One Commit at a Time

Present commits oldest first. Group each commit with its `fixup!` commits. For each:

1. **Header**: sha, message subject, plan step (`Ignis-Step:`), requirement IDs
2. **What and why**: two or three sentences, from the plan and commit message — not a restatement of the diff
3. **Look closely at**: the agent review's focus points, as file:line
4. **Stat**: `git show --stat <sha>`
5. **Diff**: `git show <sha>` — for long diffs, show the focus hunks first and offer the rest
6. **Fixups**: if any, `git show <fixup-sha>` with the finding it addresses
7. **Tests**: which tests cover this commit and that they pass

Then ask:

> "**Accept**, **change** (tell me what), **ask** (question about this commit), or **stop** here?"

Wait for the answer. Do not batch questions across commits.

- **Accept** → next commit
- **Ask** → answer from the code, then re-ask
- **Change** → record the request; continue to the next commit (changes are applied together in Step 3) unless the change would invalidate later commits, in which case say so and offer to stop
- **Stop** → save position in progress.md and end; the next run resumes there

### After the Last Commit: Discovered Scenarios

If `.ignis/review/<batch>-discovered.md` has entries, present them now, one line each with where they were found and who found them (implement / review). For each, the human chooses:

- **Add now** → Claude writes an empty test stub (name, scenario doc comment, not-written marker — same shape as `ignis-tests` Step 4). The human writes the body.
- **Defer** → moved to the `Deferred scenarios` section of `.ignis/progress.md`; the next batch's `ignis-tests` shows it first
- **Cut** → removed

Suggest; never offer to write the test body. Claude writes one only if the human explicitly asks for that specific test.

## Step 3: Apply Requested Changes

If any changes were requested or discovered scenarios were added:

1. Record the current head as the **reviewed head** in progress.md (`git rev-parse HEAD`)
2. **Added scenarios first.** Write the stubs, tell the user where they are, and wait for them to write the bodies. Commit them as `test: B1 discovered scenarios` (`Ignis-Step: B1.tests`) and add them to the batch's protected tests. Run them: a new test that fails means the code is wrong — a fixer subagent fixes it as `git commit --fixup=<sha>` against the step's commit, following `ignis-implement`'s rules, and the fix is walked through in Step 5.
3. For each change request, a fresh subagent makes the change as `git commit --fixup=<sha>` against the commit it belongs to, following `ignis-implement`'s rules. A request that needs a test written or changed is the human's to make — say which test and why, but do not offer to write it. Claude writes or changes a test only when the human explicitly asks for that specific test.
4. Run the tests

## Step 4: Fold Fixups

When every commit in the batch is accepted or changed and every discovered scenario is added, deferred, or cut, fold all fixups (agent and human-requested) into their targets:

```bash
GIT_SEQUENCE_EDITOR=: git rebase -i --autosquash "$START"
```

If the rebase conflicts, stop and report; do not resolve conflicts by guessing.

Run the tests on the result.

## Step 5: Show What Changed Since Review

If changes were requested, show exactly what moved since the reviewed head:

```bash
git range-diff "$START" <reviewed-head> HEAD
```

Walk through only the commits that changed, same format as Step 2. Loop through Steps 3–5 until the user accepts everything.

If nothing was changed, still run the range-diff against the pre-squash head so the user can see that folding fixups changed nothing unexpected.

## Step 6: Close the Batch

Update progress.md: status `accepted`, record final head.

- **More batches remain** → "B1 accepted. Run `ignis-tests` for B2." (or `ignis-implement` if B2 is a spike)
- **Last batch** → final summary:
  - `git log --oneline <branch base>..HEAD` — the full, clean history (branch base is in progress.md)
  - `git diff <branch base>..HEAD --stat`
  - Spec success criteria, each marked met / not met with evidence
  - Any ADVISORY items the user chose to defer
  - Any deferred scenarios still open — with no later batch to take them, the human decides: add now (back to Step 3), keep as a note for future work, or cut

## Step 7: Merge and Clean Up (Last Batch Only)

Ask how they want to merge: merge commit, fast-forward/rebase, or push and open a PR. **Do not merge or push without explicit instruction.**

- **Pull request**: push the branch from inside the worktree and open the PR. Leave the worktree in place until the PR merges.
- **Local merge**: Claude Code blocks git commands aimed at the main checkout while the session is in a worktree, so first call **ExitWorktree** with `action: "keep"`. Then, from the main checkout:
  ```bash
  git switch main
  git merge --no-ff worktree-ignis-<name>     # or: git merge --ff-only, per the user's choice
  ```
  If `main` has moved since the branch started, say so before merging; rebasing the branch is the user's call, and a rebase means re-running the tests.

After the merge, offer cleanup — only on a yes:

1. `.ignis/progress.md` and `.ignis/review/` are gitignored and will be deleted with the worktree. Offer to copy the review docs somewhere first.
2. Remove the worktree and branch:
   ```bash
   git worktree remove .claude/worktrees/ignis-<name>
   git branch -d worktree-ignis-<name>     # -d refuses if not fully merged; never use -D without asking
   ```

## Principles

- The human reviews every commit; Claude never marks anything accepted on their behalf
- Lead with what matters (focus points), not with the whole diff
- History stays linear and honest: fixups are visible during review and folded only after
- range-diff is the proof that a revision changed only what was asked
