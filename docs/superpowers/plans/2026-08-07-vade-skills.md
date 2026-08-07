# Vade Skills Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Create a four-skill set called "vade" (vade mecum — "walk with me") that supports a human-driven software development workflow where AI assists with planning, scaffolding, and review but the human writes all functional code.

**Architecture:** Four skills with a clear pipeline: kickoff captures requirements and tech decisions (adapting to new projects vs. feature additions, with an optional offer to create a feature worktree), scaffold bootstraps using native tooling and adds stubs, feedback gives in-progress review at the appropriate scope, and review performs a formal pre-merge check using a temporary worktree invisible to the user. Skills share a `.vade/` directory: committed files (project-spec, feature specs) live alongside gitignored runtime directories (review docs, temporary worktrees).

**Tech Stack:** Markdown skill files (agentskills.io format), bash for verification

---

## File Structure

### This repository

```
skills/
  vade-kickoff/
    SKILL.md          # Requirements + tech stack → .vade/project-spec.md; feature mode for existing projects
  vade-scaffold/
    SKILL.md          # Bootstrap with native tools + project-specific stubs
  vade-feedback/
    SKILL.md          # In-progress review, scope-aware, inline or file-based
  vade-review/
    SKILL.md          # Pre-merge review in .vade/worktrees/, report in .vade/review/
README.md             # Updated skills table
```

Symlinks to install (done in Task 6):
```
~/.claude/skills/vade-kickoff   → ~/code/claude-skills/skills/vade-kickoff
~/.claude/skills/vade-scaffold  → ~/code/claude-skills/skills/vade-scaffold
~/.claude/skills/vade-feedback  → ~/code/claude-skills/skills/vade-feedback
~/.claude/skills/vade-review    → ~/code/claude-skills/skills/vade-review
```

### `.vade/` directory layout in projects using vade

```
.vade/
  project-spec.md     ← committed: created by kickoff, source of truth for the project
  features/           ← committed: feature specs added by kickoff in feature mode
    YYYYMMDD-name.md
  review/             ← gitignored: feedback docs written by vade-feedback
    YYYYMMDD-HHmm.md
  worktrees/          ← gitignored: temporary worktrees created by vade-review
    review-<timestamp>/
```

`.gitignore` entries added to projects by vade skills:
```
.vade/review/
.vade/worktrees/
```

---

## Task 1: Create Directory Structure

**Files:**
- Create: `skills/vade-kickoff/` (directory)
- Create: `skills/vade-scaffold/` (directory)
- Create: `skills/vade-feedback/` (directory)
- Create: `skills/vade-review/` (directory)

- [ ] **Step 1: Create skill directories**

```bash
mkdir -p ~/code/claude-skills/skills/vade-kickoff
mkdir -p ~/code/claude-skills/skills/vade-scaffold
mkdir -p ~/code/claude-skills/skills/vade-feedback
mkdir -p ~/code/claude-skills/skills/vade-review
```

Expected: four new empty directories under `skills/`

- [ ] **Step 2: Verify**

```bash
ls ~/code/claude-skills/skills/
```

Expected output includes: `ffmpeg  programming-tutor  vade-feedback  vade-kickoff  vade-review  vade-scaffold`

---

## Task 2: Write vade-kickoff SKILL.md

**Files:**
- Create: `skills/vade-kickoff/SKILL.md`

- [ ] **Step 1: Write the skill file**

Create `skills/vade-kickoff/SKILL.md` with this exact content:

```markdown
---
name: vade-kickoff
description: Use when starting a new software project or adding a significant feature to an existing one - guides requirements gathering, tech stack selection, and produces a spec file that drives scaffold and review skills
---

# Vade: Kickoff

*vade mecum — walk with me*

You write the code. This skill helps you understand what to write before you write it.

## Detect Mode

Check whether a project spec already exists:

```bash
ls .vade/project-spec.md 2>/dev/null
```

- **File not found** → New project mode (Phase 1 through Phase 5 below)
- **File exists** → Feature mode (jump to Feature Mode section)

---

## New Project Mode

### Phase 1: Requirements

Work through these with the user. Do not move to Phase 2 until the user confirms the requirements are correct.

1. **Goal**: What does this software do? (one paragraph max)
2. **Non-goals**: What is explicitly out of scope?
3. **Users/callers**: Who or what uses this? (humans, other services, CLI invocations)
4. **Key behaviors**: What are the 3–5 most important things it must do?
5. **Constraints**: Performance, compatibility, security, deployment environment?
6. **Success criteria**: How will you know it's done?

If requirements are vague, ask clarifying questions one at a time. Do not present a wall of questions.

### Phase 2: Tech Stack Selection

Ask about each of these explicitly. Do NOT assume defaults. Surface preferences from memory as suggestions, but always let the user confirm or override.

1. **Language**: Which language? (if you know the user's usual preference, offer it as the default — "You usually use Python — same here?")
2. **Framework/runtime**: Any framework? This is an opportunity to experiment if desired.
3. **Dependency philosophy**:
   - Batteries-included: use the framework's full ecosystem
   - Curated: specific libraries chosen deliberately
   - Minimal: prefer stdlib, avoid dependencies
4. **Toolchain**: Package manager, build system, test runner
5. **Key libraries**: Any already decided?

"We'll figure it out later" is not a decision. Keep asking until each is answered.

### Phase 3: Architecture Sketch

Based on requirements and tech decisions, sketch:
- Major components and their responsibilities
- Data flow (how data enters, transforms, exits)
- Key interfaces between components
- Test strategy outline

Keep this brief — a short paragraph and a bullet list, not an essay. This is a thinking aid, not a design document.

### Phase 4: Produce Project Spec

Create `.vade/` directory and write `.vade/project-spec.md`:

```markdown
# [Project Name]

## Goal
[one paragraph]

## Non-Goals
- [item]

## Requirements
- [requirement]

## Tech Stack
- **Language**: [language + version if relevant]
- **Framework**: [framework, or "none"]
- **Dependency philosophy**: [batteries-included / curated / minimal]
- **Key libraries**: [list, or "none beyond stdlib"]
- **Package manager**: [tool]
- **Test runner**: [tool]

## Architecture
[paragraph sketch]

### Components
- [Component]: [one-line responsibility]

## Success Criteria
- [criterion]

## Features
<!-- Added by vade-kickoff when feature specs are created -->
```

### Phase 5: Confirm Gitignore

Add to the project's `.gitignore` if not already present:
```
.vade/review/
.vade/worktrees/
```

Do not gitignore `.vade/` itself — the project spec and feature specs should be committed.

### Phase 5: Handoff

After writing the spec:
- Confirm: "Project spec written to `.vade/project-spec.md`"
- Describe briefly what scaffold will create based on the tech stack
- Tell the user: "Run `vade-scaffold` when you're ready to generate the project structure"

---

## Feature Mode

A project spec already exists. The user is adding a new feature to an existing project.

### Step 1: Read Project Context

Read `.vade/project-spec.md` to understand the project's language, framework, architecture, and existing components. Do not re-ask about settled decisions.

### Step 2: Clarify the Feature

Ask about the new feature specifically:

1. **Feature goal**: What does this feature add or change? (one paragraph max)
2. **Scope**: Which existing components does it touch? Does it add new ones?
3. **Requirements**: What are the 2–4 key behaviors this feature must have?
4. **Non-goals**: What is explicitly out of scope for this feature?
5. **Success criteria**: How will you know this feature is done?

### Step 3: Offer a Feature Worktree (Optional)

After clarifying the feature, make a single offer:

> "Want to work on this feature in its own worktree? This lets you switch between features without stashing and makes comparisons easier. I can create one at `../[project-name]-[feature-name]/` on a new `feature/[feature-name]` branch — or you can set it up yourself, or skip it entirely."

- If yes: run `git worktree add ../[project-name]-[feature-name] -b feature/[feature-name]` and tell the user to `cd` there before continuing.
- If no or skip: proceed in the current directory.

Do not ask again or track the worktree after this point. `git worktree list` is always authoritative for the user's worktree landscape.

### Step 4: Produce Feature Spec

Write `.vade/features/YYYYMMDD-<feature-name>.md`:

```markdown
# Feature: [Feature Name]
*[date]*

## Goal
[one paragraph]

## Non-Goals
- [item]

## Requirements
- [requirement]

## Affected Components
- [Component]: [how it changes]

## New Components
- [Component]: [one-line responsibility]

## Success Criteria
- [criterion]
```

Then append a reference to the project spec's `## Features` section:
```markdown
- [Feature Name](features/YYYYMMDD-feature-name.md) — [one-line summary]
```

### Step 5: Handoff

- Confirm: "Feature spec written to `.vade/features/YYYYMMDD-<name>.md`"
- Tell the user: "Run `vade-scaffold` to add stubs for this feature"

---

## Principles

- You help the user think clearly — you do not decide for them
- Every tech decision belongs to the user; you surface options and tradeoffs
- If the user is uncertain about a choice, present 2–3 options with one-line tradeoffs, then ask
- The project spec is the source of truth; feature specs narrow scope within it
- Resist the urge to be comprehensive — a clear, short spec beats an exhaustive one
```

- [ ] **Step 2: Verify file exists and has correct frontmatter**

```bash
head -5 ~/code/claude-skills/skills/vade-kickoff/SKILL.md
```

Expected:
```
---
name: vade-kickoff
description: Use when starting a new software project...
---
```

---

## Task 3: Write vade-scaffold SKILL.md

**Files:**
- Create: `skills/vade-scaffold/SKILL.md`

- [ ] **Step 1: Write the skill file**

Create `skills/vade-scaffold/SKILL.md` with this exact content:

```markdown
---
name: vade-scaffold
description: Use after vade-kickoff to generate project structure or add stubs for a new feature - runs the language or framework's native bootstrap tool for new projects, then adds project-specific stubs and empty test skeletons for the human to fill in
---

# Vade: Scaffold

*vade mecum — walk with me*

This generates the starting structure. You fill it in.

## Before Starting

Determine which spec to read:

```bash
ls .vade/project-spec.md 2>/dev/null
ls .vade/features/ 2>/dev/null
```

- **No project-spec.md** → Tell the user: "No spec found at `.vade/project-spec.md`. Run `vade-kickoff` first."
- **project-spec.md exists, no recent feature spec** → New project scaffold. Read `project-spec.md`.
- **project-spec.md exists, feature spec present** → Feature scaffold. Read both. Ask: "Scaffolding for [feature name]?" to confirm which feature spec to use if there are multiple.

## Phase 1: Identify Bootstrap Command (New Projects Only)

For feature scaffolding on an existing project, skip to Phase 4.

Based on the tech stack in the project spec, identify the canonical project-creation command:

| Stack | Bootstrap Command |
|-------|------------------|
| Rust (binary) | `cargo new <name>` |
| Rust (library) | `cargo new --lib <name>` |
| Zig | `zig init` |
| Go | `go mod init <module-path>` |
| Python (uv) | `uv init <name>` |
| Python (poetry) | `poetry new <name>` |
| Python + Django | `django-admin startproject <name> .` |
| Python + FastAPI | `uv init <name>` (FastAPI has no project generator) |
| Node.js (bare) | `npm init -y` |
| Node.js + Vite | `npm create vite@latest <name>` |
| Next.js | `npx create-next-app@latest <name>` |
| Ruby + Rails | `rails new <name>` |
| Elixir | `mix new <name>` |
| Elixir + Phoenix | `mix phx.new <name>` |

If the tech stack is not in this table:
> "I don't know the standard scaffold command for [stack]. Do you know the command to use, or should I generate the project structure manually?"

**Never hand-craft files a bootstrap command would create.** The bootstrap command owns the base structure.

## Phase 2: Generate Manifest

Before running anything, show the human a manifest and wait for explicit approval.

For a new project:
```
## Scaffold Plan

**Phase 1 — Bootstrap**
Command: `zig init`
Will create:
  - src/main.zig
  - src/root.zig
  - build.zig
  - build.zig.zon

**Phase 2 — Project-specific additions**
Add (stubs only, no implementation):
  - src/ffi.zig        — C bindings interface
  - tests/ffi_test.zig — 3 empty named tests

Modify:
  - build.zig — add C library linkage for libfoo

Not creating: package manager files (minimal deps philosophy per spec)

Proceed? (yes to continue, or describe adjustments)
```

For a feature addition:
```
## Feature Scaffold Plan — [Feature Name]

Add (stubs only, no implementation):
  - src/search.py        — search index interface
  - src/search_index.py  — index storage and retrieval
  - tests/test_search.py — 4 empty named tests

Modify:
  - src/app.py — register /search route (stub only)

Proceed? (yes to continue, or describe adjustments)
```

Do not run any commands or write any files until the user says yes.

## Phase 3: Execute Bootstrap (New Projects Only)

Run the bootstrap command from the manifest. Show its output. Do not suppress errors or warnings.

If the bootstrap command fails, stop and report the error. Do not attempt to work around it by hand-crafting files.

## Phase 4: Apply Project-Specific Customizations

Add or modify only what the bootstrap command did not create (or, for features, what does not already exist).

### Source stubs

Function and type signatures only — no implementation bodies:

```python
# src/parser.py

def parse_config(path: str) -> dict:
    """Parse configuration from a TOML file."""
    ...

def validate(config: dict) -> list[str]:
    """Return a list of validation error messages, empty if valid."""
    ...
```

```zig
// src/ffi.zig
const std = @import("std");
const c = @cImport(@cInclude("libfoo.h"));

pub fn init() !void {
    // not implemented
}

pub fn process(input: []const u8) ![]u8 {
    // not implemented
    _ = input;
    return error.NotImplemented;
}
```

If you don't know the idiomatic stub pattern for the language, say so and ask.

### Test stubs

Named test cases with empty or minimal bodies. The human fills these in. Test names should describe the behavior being tested, not the implementation.

```python
# tests/test_parser.py
import pytest
from src.parser import parse_config, validate

def test_parse_valid_config_returns_dict():
    pass  # TODO

def test_parse_missing_file_raises():
    pass  # TODO

def test_validate_catches_missing_required_fields():
    pass  # TODO
```

```zig
// tests/ffi_test.zig
const std = @import("std");
const ffi = @import("../src/ffi.zig");

test "init succeeds with valid library" {
    // TODO
}

test "process returns empty slice for empty input" {
    // TODO
}

test "process returns error for null input" {
    // TODO
}
```

### Config modifications

Only changes required by the spec. Add a brief comment explaining what was changed and why.

## Phase 5: Confirm Gitignore (New Projects Only)

Ensure `.gitignore` contains:
```
.vade/review/
.vade/worktrees/
```

Add if missing. Do not gitignore `.vade/` itself.

## Handoff

After scaffolding completes:
- List what was created (brief, not exhaustive)
- List the stubs the human needs to implement, in suggested order
- Note where the test stubs are
- Say: "When you want feedback on your progress, run `vade-feedback`"

## Principles

- Generate signatures and stubs, never implementations
- Test stub names describe behavior, not code structure
- Use the language's idiomatic conventions for everything (file names, module structure, naming)
- The bootstrap command owns the base structure — do not duplicate or override it
- If uncertain about idiomatic conventions, ask rather than guess
```

- [ ] **Step 2: Verify**

```bash
head -5 ~/code/claude-skills/skills/vade-scaffold/SKILL.md
```

Expected:
```
---
name: vade-scaffold
description: Use after vade-kickoff...
---
```

---

## Task 4: Write vade-feedback SKILL.md

**Files:**
- Create: `skills/vade-feedback/SKILL.md`

- [ ] **Step 1: Write the skill file**

Create `skills/vade-feedback/SKILL.md` with this exact content:

```markdown
---
name: vade-feedback
description: Use when you want in-progress feedback on code you're writing - reviews your current diff, a specific file, or selected lines and provides focused feedback without altering functional code; use --inline to add REVIEW comments directly in source files
---

# Vade: Feedback

*vade mecum — walk with me*

In-progress review. You write; this guides.

## Step 1: Check for Prior Unaddressed Feedback

Before generating new feedback, scan for anything already open:

```bash
# Inline comments
rg 'REVIEW:' .

# Feedback docs
ls -lt .vade/review/ 2>/dev/null | head -5
```

If anything is found, surface it before continuing:
> "You have [N] open REVIEW: comments and/or [M] feedback docs in `.vade/review/`. Address these first, or continue to new feedback?"

Do not block — the human decides. If they say continue, proceed.

## Step 2: Determine Scope and Mode

Parse how the skill was invoked:

| Invocation | Scope | Default Mode |
|-----------|-------|------|
| `vade-feedback` | Uncommitted changes (`git diff`) | File-based |
| `vade-feedback src/foo.py` | Single file | Inline if ≤ 200 lines, file-based if larger |
| `vade-feedback src/foo.py:40-55` | Specific lines | Always inline |
| `vade-feedback --branch` | Full branch diff vs. origin/main | File-based |
| Any of the above + `--inline` | Same scope | Always inline |

**Read broadly, write narrowly.** When reviewing specific lines or a small file, read the full file and any imports/dependencies for context. Feedback is targeted only at the specified scope — not the context you read to understand it.

## Step 3: Generate Feedback

### Severity levels

- **BLOCKING**: Must address before continuing. Correctness bug, security issue, logic that cannot work.
- **ADVISORY**: Should address; the human's call. Design concern, missing edge case, unclear intent.
- **NOTE**: Minor observation. Naming, style, optional improvement.

Only include findings you are confident about. If you don't have enough context to be sure, say so in the note: "I may be missing context here, but…"

### Inline mode

Add comments directly in the source file on the relevant line. One comment per issue. One or two sentences max.

```python
# REVIEW [BLOCKING]: This doesn't handle None — will raise AttributeError when session expires.
result = user.token.encode()

# REVIEW [ADVISORY]: This comparison is timing-vulnerable for secrets; consider hmac.compare_digest().
if token == stored_token:

# REVIEW [NOTE]: 'd' is unclear here; 'token_data' would be more readable.
d = response.json()
```

```zig
// REVIEW [BLOCKING]: allocator is never freed — this leaks on every call.
const buf = try allocator.alloc(u8, 1024);

// REVIEW [ADVISORY]: this returns void but the caller on line 47 checks the return value.
pub fn process(input: []const u8) void {
```

Do not alter any functional code. Add comments only.

### File-based mode

Create `.vade/review/` if it doesn't exist, then write `.vade/review/YYYYMMDD-HHmm.md`:

```markdown
# Feedback: [scope description]
*[ISO timestamp] — [git branch]*

## BLOCKING

### src/auth.py:83 — Missing null check
`user.token` can be None when the session expires (see `session.py:112`).
Calling `.encode()` on None raises `AttributeError` before the response is sent.

## ADVISORY

### src/auth.py:91 — Timing-vulnerable token comparison
`==` on strings is not constant-time. For secrets, use `hmac.compare_digest()`.

## NOTE

### src/auth.py:78 — Naming
`d` → `token_data` would clarify intent at a glance.
```

After writing, confirm: "Feedback written to `.vade/review/YYYYMMDD-HHmm.md`"

## Step 4: Invite Dialogue

After delivering feedback, always add:

> "Disagree with any of these? Tell me which point and why — I'll reconsider."

If the human pushes back:
- Engage with their reasoning technically, not defensively
- If they're right, withdraw or revise the note explicitly: "You're right — [reason]. Removing that note."
- If you still disagree after hearing their reasoning, say why in one sentence and leave the decision to them
- The human decides what to act on; this is not a checklist of requirements

## Step 5: Reminder (inline mode only)

After inline mode, always end with:
> "To find all open REVIEW comments: `rg 'REVIEW:' .`"

## Principles

- You observe and suggest; the human decides
- Never alter functional code, even for a BLOCKING issue — report it, don't fix it
- Feedback is a starting point for discussion, not a list of orders
- Prefer specific, actionable notes over vague observations ("this is confusing")
- If you're not confident, say so explicitly rather than stating something uncertain as fact
```

- [ ] **Step 2: Verify**

```bash
head -5 ~/code/claude-skills/skills/vade-feedback/SKILL.md
```

Expected:
```
---
name: vade-feedback
description: Use when you want in-progress feedback...
---
```

---

## Task 5: Write vade-review SKILL.md

**Files:**
- Create: `skills/vade-review/SKILL.md`

- [ ] **Step 1: Write the skill file**

Create `skills/vade-review/SKILL.md` with this exact content:

```markdown
---
name: vade-review
description: Use before merging to main - performs a thorough pre-merge review in an isolated git worktree under .vade/worktrees/, checks test and lint results, looks for blocking issues, and gives a clear merge recommendation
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
```

- [ ] **Step 2: Verify**

```bash
head -5 ~/code/claude-skills/skills/vade-review/SKILL.md
```

Expected:
```
---
name: vade-review
description: Use before merging to main...
---
```

---

## Task 6: Install Symlinks and Update README

**Files:**
- Modify: `README.md`

- [ ] **Step 1: Install symlinks**

```bash
ln -s ~/code/claude-skills/skills/vade-kickoff ~/.claude/skills/vade-kickoff
ln -s ~/code/claude-skills/skills/vade-scaffold ~/.claude/skills/vade-scaffold
ln -s ~/code/claude-skills/skills/vade-feedback ~/.claude/skills/vade-feedback
ln -s ~/code/claude-skills/skills/vade-review ~/.claude/skills/vade-review
```

- [ ] **Step 2: Verify symlinks**

```bash
ls -la ~/.claude/skills/ | grep vade
```

Expected: four symlinks pointing to `~/code/claude-skills/skills/vade-*`

- [ ] **Step 3: Update README.md skills table**

Add four rows to the skills table in `README.md`:

```markdown
| [vade-kickoff](skills/vade-kickoff/) | Requirements gathering, tech stack selection, and spec file generation; adapts to new projects and feature additions |
| [vade-scaffold](skills/vade-scaffold/) | Bootstrap projects with native tooling and add project-specific source stubs and test skeletons |
| [vade-feedback](skills/vade-feedback/) | In-progress code review with scope-aware inline or file-based feedback in `.vade/review/` |
| [vade-review](skills/vade-review/) | Pre-merge review in an isolated `.vade/worktrees/` worktree with merge readiness recommendation |
```

- [ ] **Step 4: Verify README updated**

```bash
grep vade ~/code/claude-skills/README.md
```

Expected: four lines containing vade skill entries

- [ ] **Step 5: Commit**

```bash
cd ~/code/claude-skills
git add skills/vade-kickoff/SKILL.md skills/vade-scaffold/SKILL.md skills/vade-feedback/SKILL.md skills/vade-review/SKILL.md README.md
git commit -m "feat: add vade skill set for human-driven development workflow"
```

---

## Task 7: Verify Skills with superpowers:writing-skills

Use the `superpowers:writing-skills` skill to verify each SKILL.md before considering this complete. That skill checks for common issues in skill files (missing frontmatter, trigger conditions, unclear behavior specs).

- [ ] **Step 1: Invoke writing-skills verification**

Use Skill tool: `superpowers:writing-skills` — pass it each vade skill file path for review.

- [ ] **Step 2: Apply any corrections found**

Fix issues inline. No need to re-verify after fixing unless writing-skills flagged structural problems.

---
