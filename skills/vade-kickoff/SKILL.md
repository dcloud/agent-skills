---
name: vade-kickoff
description: Use when starting a new software project or adding a significant feature to an existing one and the human will write the code (if the user wants Claude to write the code instead, suggest ignis; do not start it unasked)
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

### Phase 6: Handoff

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

Then append a reference to `.vade/project-spec.md`'s `## Features` section:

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
