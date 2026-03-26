# ffmpeg Skill Design

**Date:** 2026-03-25
**Status:** Approved
**Scope:** Personal Claude Code skill for full ffmpeg reference

---

## Overview

A personal Claude Code skill that gives Claude deep, living knowledge of ffmpeg — covering the full tool surface (filters, encoding, formats, stream manipulation, audio, and creative color work). The skill is structured as a command generator and guide: Claude produces ffmpeg commands and explanations; the user runs them.

---

## Goals

- Enable Claude to generate accurate, complex ffmpeg commands without guessing
- Provide deep coverage of haldCLUT and LUT-based color grading for creative coding projects
- Stay current via a structured refresh protocol rather than becoming stale knowledge
- Follow the [agentskills.io specification](https://agentskills.io/specification)
- Persist in a git repo (`claude-skills`) so the skill survives machine migrations

---

## Non-Goals

- Claude executing ffmpeg commands directly (user runs all commands)
- Real-time preview or interactive tooling
- MCP server or other infrastructure

---

## Location & Repository

| Item | Path |
|---|---|
| Skill directory | `~/.claude/skills/ffmpeg/` |
| Git repo | `~/code/claude-skills/` |
| Skill path in repo | `skills/ffmpeg/` |
| Symlink (optional) | `~/.claude/skills/ffmpeg` → `~/code/claude-skills/skills/ffmpeg` |

The `claude-skills` repo is the canonical home for all personal skills. The ffmpeg skill is the first entry.

---

## Directory Structure

```
skills/ffmpeg/
  SKILL.md                        # Frontmatter + lean entry point (<500 lines)
  references/
    color-grading.md              # LUTs, haldCLUT, 3D LUTs, color spaces, curves, levels
    filters-reference.md          # Distilled filter catalog: key options + examples (~50 filters)
    encoding-formats.md           # Codecs, containers, quality settings, hardware acceleration
    stream-manipulation.md        # Trimming, concatenation, muxing, metadata, subtitles
    audio.md                      # Audio filters, mixing, normalization, codec settings
    creative-patterns.md          # Recipes: film emulation, grain, halation, glitch, batch processing
    maintenance.md                # Refresh protocol: commands to run, what to check, how to update
  scripts/
    refresh-check.sh              # Dumps current ffmpeg help output for comparison
```

---

## SKILL.md Frontmatter

```yaml
---
name: ffmpeg
description: >
  Full ffmpeg reference for generating commands, working with filters, codecs,
  formats, and creative image/video manipulation including haldCLUT and LUT-based
  color grading. Use when the user asks about ffmpeg, video processing, image
  manipulation, color grading, CLUTs, or any media conversion task.
compatibility: Requires ffmpeg installed (tested with ffmpeg 8.1)
metadata:
  last-validated: "2026-03-25"
  ffmpeg-version: "8.1"
---
```

---

## Content Architecture

### SKILL.md body (lean entry point)
- ffmpeg command structure mental model (inputs → filtergraph → outputs)
- Filter graph syntax primer (simple chains vs. complex graphs with labels)
- How to use the live help system: `ffmpeg -h filter=<name>`, `ffmpeg -filters`, `ffmpeg -encoders`, `ffprobe`
- Index of reference files with one-line descriptions of when to load each
- General command-generation principles (quote complex filtergraphs, use `-vf` vs `-filter_complex`, etc.)

### references/color-grading.md
Built from: `ffmpeg -h filter=haldclut`, `lut3d`, `lut1d`, `lut2`, `colorspace`, `colorbalance`, `curves`, `colorlevels`, `colorchannelmixer` plus `ffmpeg-all` LUT sections.

Covers:
- haldCLUT format & structure: hald level sizes (8, 16, 32, 64), how the 2D PNG encodes a 3D color transform, identity CLUT as baseline, valid pixel format requirements (the contract between any CLUT generator and ffmpeg)
- haldCLUT application: generating identity images, applying `.png` CLUTs, chaining with other filters, intensity blending
- 3D LUTs: applying `.cube` files with `lut3d`, intensity control
- 1D LUTs: `lut1d` for `.cube`/`.m3d` files
- Color space conversion: `colorspace` filter, yuv/rgb handling
- Curves, levels, color balance, channel mixing

### references/filters-reference.md
Built from: `ffmpeg -filters` output + `ffmpeg -h filter=<name>` for ~50 most-used filters.

Organized by category:
- Color/tone: `eq`, `curves`, `colorbalance`, `colorlevels`, `colorchannelmixer`, `colortemperature`
- Spatial: `scale`, `crop`, `pad`, `overlay`, `rotate`, `flip`
- Blur/sharpen: `unsharp`, `gblur`, `avgblur`, `smartblur`
- Noise/grain: `noise`, `hqdn3d`, `nlmeans`
- Compositing: `blend`, `mix`, `overlay`, `alphamerge`
- Analysis: `histogram`, `waveform`, `vectorscope`
- Utility: `trim`, `setpts`, `fps`, `format`, `split`, `null`

### references/encoding-formats.md
Built from: `ffmpeg -encoders`, `ffmpeg -decoders`, `ffmpeg -formats`, `ffmpeg -h encoder=<name>` for common codecs.

Covers: H.264/H.265/AV1/VP9, ProRes, DNxHD, lossless options, container choices, CRF/bitrate/quality settings, hardware acceleration (VideoToolbox on macOS), pixel format handling.

### references/stream-manipulation.md
Built from: `ffmpeg-all` stream selection and filtering sections.

Covers: trimming (`-ss`, `-to`, `-t`), concat demuxer, stream mapping (`-map`), muxing multiple inputs, metadata writing, chapter marks, subtitle handling.

### references/audio.md
Built from: `ffmpeg -h filter=<name>` for audio filters + encoder list.

Covers: `loudnorm`, `volume`, `equalizer`, `highpass`/`lowpass`, `aresample`, mixing multiple audio streams, codec settings (AAC, FLAC, Opus, MP3).

### references/creative-patterns.md
Hand-crafted recipes for visual/creative work:
- haldCLUT workflow end-to-end (generate identity → edit in image editor → apply to video)
- haldCLUT application from programmatically-generated sources: what ffmpeg requires from any PNG CLUT regardless of how it was generated (pixel format, dimensions, level sizing) — supports experimental workflows where CLUTs are generated or mutated via code
- Film emulation pipeline (grain + halation + vignette + color grade)
- Batch processing with shell loops and ffmpeg
- Glitch effects, datamoshing, interlace simulation
- Split-toning, cross-processing looks
- Generating test patterns and reference frames

### scripts/refresh-check.sh
Runs a battery of ffmpeg discovery commands and saves output to a timestamped file for manual comparison:
```bash
ffmpeg -version
ffmpeg -filters
ffmpeg -encoders
ffmpeg -decoders
ffmpeg -formats
ffmpeg -h filter=haldclut
ffmpeg -h filter=lut3d
ffmpeg -h filter=colorspace
# ... key filters
```

### references/maintenance.md
Refresh protocol (run twice yearly or after ffmpeg version upgrades):

1. Run `scripts/refresh-check.sh` — saves output to `~/.cache/ffmpeg-skill-refresh-<date>.txt` (script creates `~/.cache` if missing)
2. Diff against current reference files — look for new filters, changed option names, removed flags
3. Update `ffmpeg-version` and `last-validated` in `SKILL.md` frontmatter
4. Update affected `references/*.md` files
5. Commit: `chore: ffmpeg skill refresh — <date>, ffmpeg <version>`

---

## Knowledge Sourcing Strategy

| Content type | Source |
|---|---|
| Filter options + syntax | `ffmpeg -h filter=<name>` (distilled into references) |
| Filter catalog | `ffmpeg -filters` (distilled into filters-reference.md) |
| Codec/format details | `ffmpeg -encoders/-formats` (distilled into encoding-formats.md) |
| Creative recipes | Hand-crafted (not derivable from man pages) |
| Obscure/new filters | Live lookup via `ffmpeg -h filter=<name>` at query time |
| Version-specific behavior | Live lookup + maintenance refresh |

---

## Maintenance Schedule

| Trigger | Action |
|---|---|
| Every ~6 months | Full refresh protocol |
| After `brew upgrade ffmpeg` | Check version, run refresh if major/minor bump |
| When a command fails unexpectedly | Check if filter/option changed, update relevant reference file |

---

## Out of Scope

- ffplay, ffserver, libav* API usage
- Building ffmpeg from source
- Windows-specific paths or tooling
