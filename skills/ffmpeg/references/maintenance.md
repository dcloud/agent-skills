# ffmpeg Skill Maintenance

Run this refresh protocol **twice per year** or after any ffmpeg major/minor version upgrade.

## Trigger Conditions

| Trigger | Action |
|---|---|
| Every ~6 months | Full refresh |
| `brew upgrade ffmpeg` produces a new minor/major version | Run refresh |
| A command generated from this skill fails unexpectedly | Check relevant reference file, update if needed |

## Refresh Protocol

### Step 1: Check current version

```bash
ffmpeg -version | head -3
```

Compare to `ffmpeg-version` in `SKILL.md` frontmatter. If different, continue.

### Step 2: Run refresh script

```bash
bash ~/code/claude-skills/skills/ffmpeg/scripts/refresh-check.sh
```

Output saved to `~/.cache/ffmpeg-skill-refresh-<date>.txt` (script creates `~/.cache` if missing).

### Step 3: Review for changes

Open the output file and look for:
- New filters in `ffmpeg -filters` not in `filters-reference.md`
- Changed option names or defaults in `ffmpeg -h filter=<name>` output
- New encoders/decoders not covered in `encoding-formats.md`
- Removed or deprecated filters (marked with `[deprecated]` in help output)

### Step 4: Update affected reference files

Edit the relevant `references/*.md` files. Focus on:
- New color/LUT filters → `color-grading.md`
- New video filters → `filters-reference.md`
- New codecs → `encoding-formats.md`

### Step 5: Update SKILL.md frontmatter

```yaml
metadata:
  last-validated: "YYYY-MM-DD"
  ffmpeg-version: "X.Y"
```

### Step 6: Commit

```bash
cd ~/code/claude-skills
git add skills/ffmpeg/
git commit -m "chore: ffmpeg skill refresh — <date>, ffmpeg <version>"
```

## What NOT to update automatically

- `creative-patterns.md` — hand-crafted recipes; only update if a filter used in a recipe has changed options or been removed
- `SKILL.md` body — only update if the mental model or help system commands have changed
