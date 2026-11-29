---
name: vade-feedback
description: Use when you want in-progress feedback on code you (the human) are writing; pass a file path or file:line range for focused review, or --inline to add REVIEW comments directly in source files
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

**Read broadly, write narrowly.** When reviewing specific lines or a small file, read the full file and any imports/dependencies for context. Feedback is targeted only at the specified scope — not the surrounding context you read to understand it.

## Step 3: Generate Feedback

### Severity levels

- **BLOCKING**: Must address before continuing. Correctness bug, security issue, logic that cannot work.
- **ADVISORY**: Should address; the human's call. Design concern, missing edge case, unclear intent.
- **NOTE**: Minor observation. Naming, style, optional improvement.

Only include findings you are confident about. If you don't have enough context to be sure, say so: "I may be missing context here, but…"

### Inline mode

Add comments directly in the source file on the relevant line. One comment per issue. One or two sentences max. Do not alter any functional code — add comments only.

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
