---
name: vade-scaffold
description: Use after vade-kickoff (human-written code workflow) when ready to generate project structure for a new project or add stubs for a new feature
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
- **project-spec.md exists, no feature specs** → New project scaffold. Read `project-spec.md`.
- **project-spec.md exists, feature specs present** → Feature scaffold. Read both. If multiple feature specs exist, ask: "Scaffolding for which feature?" and let the user choose.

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
