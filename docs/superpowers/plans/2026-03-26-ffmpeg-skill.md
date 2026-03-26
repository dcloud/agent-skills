# ffmpeg Skill Implementation Plan

> **For agentic workers:** REQUIRED: Use superpowers:subagent-driven-development (if subagents available) or superpowers:executing-plans to implement this plan. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a spec-compliant ffmpeg skill at `~/code/claude-skills/skills/ffmpeg/` and symlink it into `~/.claude/skills/` so Claude Code can invoke it.

**Architecture:** A lean `SKILL.md` entry point (frontmatter + mental model + index) plus seven focused `references/` files built from live ffmpeg help output and hand-crafted recipes, plus a `scripts/refresh-check.sh` for periodic maintenance. Content is distilled from `ffmpeg -h`, `ffmpeg -filters`, `ffmpeg -encoders`, and `ffmpeg-all` for the most useful patterns; live help system usage covers the rest.

**Tech Stack:** ffmpeg 8.1 (Homebrew), Bash, Markdown, agentskills.io spec

---

## File Structure

| File | Responsibility |
|---|---|
| `skills/ffmpeg/SKILL.md` | Frontmatter, ffmpeg mental model, filter graph primer, help system usage, reference index |
| `skills/ffmpeg/references/color-grading.md` | haldCLUT format/structure/application, 3D/1D LUTs, color space conversion, curves, levels |
| `skills/ffmpeg/references/filters-reference.md` | Distilled catalog of ~50 most-used filters by category |
| `skills/ffmpeg/references/encoding-formats.md` | Codecs, containers, quality settings, hardware acceleration |
| `skills/ffmpeg/references/stream-manipulation.md` | Trimming, concat, stream mapping, muxing, metadata |
| `skills/ffmpeg/references/audio.md` | Audio filters, mixing, normalization, codec settings |
| `skills/ffmpeg/references/creative-patterns.md` | Hand-crafted recipes: film emulation, grain, haldCLUT workflows, glitch, batch |
| `skills/ffmpeg/references/maintenance.md` | Twice-yearly refresh protocol |
| `skills/ffmpeg/scripts/refresh-check.sh` | Dumps ffmpeg help output to `~/.cache/` for diff comparison |

---

## Chunk 1: Skill Scaffold and SKILL.md

**Files:**
- Create: `skills/ffmpeg/SKILL.md`
- Create: `skills/ffmpeg/references/` (directory)
- Create: `skills/ffmpeg/scripts/` (directory)

- [ ] **Step 1: Create directory structure**

```bash
mkdir -p ~/code/claude-skills/skills/ffmpeg/references
mkdir -p ~/code/claude-skills/skills/ffmpeg/scripts
```

Expected: directories created, no output.

- [ ] **Step 2: Verify frontmatter fields before writing**

The `name` field must match the directory name exactly. Confirm:
- Directory: `ffmpeg` → `name: ffmpeg` ✓
- `name` is lowercase, no consecutive hyphens ✓
- `description` is under 1024 characters ✓
- `compatibility` is under 500 characters ✓

- [ ] **Step 3: Write SKILL.md**

Create `skills/ffmpeg/SKILL.md`:

```markdown
---
name: ffmpeg
description: >
  Full ffmpeg reference for generating commands, working with filters, codecs,
  formats, stream manipulation, audio, and creative image/video manipulation
  including haldCLUT and LUT-based color grading. Use when the user asks about
  ffmpeg, video processing, image manipulation, color grading, CLUTs, 3D LUTs,
  format conversion, encoding, or any media processing task.
compatibility: Requires ffmpeg installed (tested with ffmpeg 8.1)
metadata:
  last-validated: "2026-03-26"
  ffmpeg-version: "8.1"
---

# ffmpeg Reference

## Command Structure Mental Model

Every ffmpeg command follows this shape:

```
ffmpeg [global options] {[input options] -i input} ... {[output options] output} ...
```

Key rules:
- Options apply to the **next** file. `-ss` before `-i` seeks the input (fast); after `-i` seeks the output (slow decode).
- Multiple `-i` inputs are indexed: `[0:v]` = first input video, `[1:a]` = second input audio.
- `-vf` is shorthand for a single video filtergraph. Use `-filter_complex` for graphs with multiple inputs/outputs.

## Filter Graph Syntax

**Simple chain** (single input/output):
```bash
ffmpeg -i in.mp4 -vf "scale=1280:720,unsharp=5:5:1.0" out.mp4
```

**Complex graph** (multiple inputs, labels):
```bash
ffmpeg -i video.mp4 -i clut.png \
  -filter_complex "[0:v][1:v]haldclut" \
  out.mp4
```

Labels: `[label]` names a stream. Connect filters: `[0:v]scale=1920:1080[scaled];[scaled]unsharp[out]`.

Escape commas and colons inside filter option values with `\,` and `\:`.

## Live Help System

Use these when the references don't cover something or you need current option names:

```bash
ffmpeg -h filter=<name>          # Full options for a specific filter
ffmpeg -filters                  # All available filters with type (V/A/N) and flags
ffmpeg -encoders                 # All encoders
ffmpeg -decoders                 # All decoders
ffmpeg -formats                  # All mux/demux formats
ffmpeg -h encoder=<name>         # Full options for a specific encoder
ffmpeg -pix_fmts                 # All pixel formats
ffmpeg -h full                   # Everything (very long)
ffprobe -show_streams input.mp4  # Probe file streams
ffprobe -v quiet -print_format json -show_format -show_streams input.mp4
```

## Reference Index

Load these files when relevant:

| File | When to load |
|---|---|
| [color-grading.md](references/color-grading.md) | haldCLUT, LUTs, color correction, color space conversion |
| [filters-reference.md](references/filters-reference.md) | Looking up a specific filter's options and usage |
| [encoding-formats.md](references/encoding-formats.md) | Codec choice, quality settings, format conversion, hardware encoding |
| [stream-manipulation.md](references/stream-manipulation.md) | Trimming, cutting, joining, stream mapping, metadata |
| [audio.md](references/audio.md) | Audio filters, normalization, mixing, audio codecs |
| [creative-patterns.md](references/creative-patterns.md) | Film looks, grain, halation, haldCLUT workflows, glitch, batch processing |
| [maintenance.md](references/maintenance.md) | Updating this skill after ffmpeg upgrades |

## General Principles

- Always check input pixel format with `ffprobe` before applying color filters — many filters require `rgb24`, `rgba`, or specific YUV formats.
- Use `-c:a copy` to pass audio through unchanged when only processing video.
- Use `-c:v copy` to pass video through when only processing audio.
- Lossless intermediate: use `ffv1` or `png` sequence for multi-step processing to avoid generation loss.
- Quote the entire filtergraph string to avoid shell interpretation of `;`, `,`, and `[`.
- Use `-y` to overwrite output without prompting; `-n` to never overwrite.
```

- [ ] **Step 4: Validate SKILL.md frontmatter manually**

Check that:
- `name: ffmpeg` matches directory name
- Description is non-empty and explains both what and when
- No placeholder text or TODOs in the file

- [ ] **Step 5: Commit scaffold**

```bash
cd ~/code/claude-skills
git add skills/
git commit -m "feat: add ffmpeg skill scaffold and SKILL.md entry point"
```

---

## Chunk 2: Color Grading Reference

**Files:**
- Create: `skills/ffmpeg/references/color-grading.md`

- [ ] **Step 1: Gather filter help output**

Run and note the options for each filter:

```bash
ffmpeg -h filter=haldclut 2>&1
ffmpeg -h filter=lut3d 2>&1
ffmpeg -h filter=lut1d 2>&1
ffmpeg -h filter=lut2 2>&1
ffmpeg -h filter=colorspace 2>&1
ffmpeg -h filter=colorbalance 2>&1
ffmpeg -h filter=curves 2>&1
ffmpeg -h filter=colorlevels 2>&1
ffmpeg -h filter=colorchannelmixer 2>&1
ffmpeg -h filter=colortemperature 2>&1
ffmpeg -h filter=colormatrix 2>&1
```

- [ ] **Step 2: Write color-grading.md**

Create `skills/ffmpeg/references/color-grading.md` with these sections:

**Section: haldCLUT Format & Structure**
- What a haldCLUT is: a 2D PNG that encodes a 3D color lookup table
- Hald levels: level L → image is `(L²) × (L²)` pixels, contains `L³` color entries
  - Level 8: 64×64 px, 512 entries per channel
  - Level 16: 256×256 px, 4096 entries per channel (most common)
  - Level 32: 1024×1024 px, 32768 entries per channel
  - Level 64: 4096×4096 px — rarely needed
- Identity CLUT: maps every color to itself — the neutral baseline for generating/editing CLUTs
- Pixel format requirement: ffmpeg expects `rgb24` or `rgba` PNG — do not use YUV
- How a CLUT generator must structure output: pixels are ordered so that the input RGB value determines position, output RGB value determines the color stored at that position

**Section: Generating an Identity haldCLUT**
```bash
# Level 16 identity (256x256 PNG) — standard starting point
ffmpeg -f lavfi -i haldclutsrc=16 identity16.png

# Level 8 (faster, less precision)
ffmpeg -f lavfi -i haldclutsrc=8 identity8.png
```

**Section: Applying a haldCLUT to Video**
```bash
# Basic: apply clut.png to input.mp4
ffmpeg -i input.mp4 -i clut.png \
  -filter_complex "[0:v][1:v]haldclut" \
  output.mp4

# With interpolation mode (tetrahedral is default and best quality)
ffmpeg -i input.mp4 -i clut.png \
  -filter_complex "[0:v][1:v]haldclut=interp=tetrahedral" \
  output.mp4

# Process only the first frame of CLUT (when CLUT video has multiple frames)
ffmpeg -i input.mp4 -i clut.mp4 \
  -filter_complex "[0:v][1:v]haldclut=clut=first" \
  output.mp4
```

**Section: Applying a haldCLUT to Images**
```bash
ffmpeg -i input.jpg -i clut.png \
  -filter_complex "[0:v][1:v]haldclut" \
  output.jpg
```

**Section: Chaining haldCLUT with Other Filters**
```bash
# Apply CLUT then add grain
ffmpeg -i input.mp4 -i clut.png \
  -filter_complex "[0:v][1:v]haldclut[graded];[graded]noise=alls=20:allf=t" \
  output.mp4

# Scale first, then apply CLUT
ffmpeg -i input.mp4 -i clut.png \
  -filter_complex "[0:v]scale=1920:1080[scaled];[scaled][1:v]haldclut" \
  output.mp4
```

**Section: 3D LUTs (.cube files)**
```bash
# Apply a .cube LUT
ffmpeg -i input.mp4 -vf "lut3d=file=my_look.cube" output.mp4

# With intensity (blend between original and graded, 0.0-1.0)
ffmpeg -i input.mp4 -vf "lut3d=file=my_look.cube:interp=tetrahedral" output.mp4

# Interpolation modes: nearest, trilinear, tetrahedral (default, best)
```

**Section: 1D LUTs**
```bash
# Apply a 1D .cube or .m3d LUT
ffmpeg -i input.mp4 -vf "lut1d=file=grade.cube" output.mp4
```

**Section: Color Space Conversion**
```bash
# Convert from BT.709 to BT.2020
ffmpeg -i input.mp4 -vf "colorspace=all=bt2020:iall=bt709" output.mp4

# Convert pixel format (e.g., to rgb24 before LUT processing)
ffmpeg -i input.mp4 -vf "format=rgb24,lut3d=file=my.cube,format=yuv420p" output.mp4
```

**Section: Curves**
```bash
# Apply S-curve for contrast
ffmpeg -i input.mp4 -vf "curves=all='0/0 0.25/0.20 0.5/0.5 0.75/0.80 1/1'" output.mp4

# Adjust individual channels
ffmpeg -i input.mp4 -vf "curves=red='0/0 0.5/0.6 1/1':blue='0/0 0.5/0.4 1/1'" output.mp4
```

**Section: Levels, Balance, Channel Mixing**
```bash
# Color levels (input/output black/white points)
ffmpeg -i input.mp4 -vf "colorlevels=rimin=0.05:gimin=0.05:bimin=0.05" output.mp4

# Color balance (shadows/midtones/highlights per channel)
ffmpeg -i input.mp4 -vf "colorbalance=ss=0.1:ms=-0.1:hs=0.05" output.mp4

# Channel mixer (e.g., desaturate toward red channel)
ffmpeg -i input.mp4 -vf "colorchannelmixer=rr=0.5:rg=0.3:rb=0.2" output.mp4
```

- [ ] **Step 3: Commit**

```bash
cd ~/code/claude-skills
git add skills/ffmpeg/references/color-grading.md
git commit -m "feat: add color-grading reference (haldCLUT, LUTs, color ops)"
```

---

## Chunk 3: Filters Reference

**Files:**
- Create: `skills/ffmpeg/references/filters-reference.md`

- [ ] **Step 1: Gather filter inventory**

```bash
ffmpeg -filters 2>&1 | grep -E "^\s+[T.][S.][C.]\s" | head -100
ffmpeg -h filter=scale 2>&1 | head -30
ffmpeg -h filter=eq 2>&1 | head -30
ffmpeg -h filter=unsharp 2>&1 | head -20
ffmpeg -h filter=noise 2>&1 | head -20
ffmpeg -h filter=blend 2>&1 | head -30
ffmpeg -h filter=overlay 2>&1 | head -20
ffmpeg -h filter=histogram 2>&1 | head -20
ffmpeg -h filter=waveform 2>&1 | head -20
```

- [ ] **Step 2: Write filters-reference.md**

Create `skills/ffmpeg/references/filters-reference.md` organized by category. For each filter include: what it does, key options with types/defaults, and a minimal example.

**Categories to cover:**

*Color & Tone*: `eq`, `curves`, `colorbalance`, `colorlevels`, `colorchannelmixer`, `colortemperature`, `colorcontrast`, `colorize`, `chromahold`, `colorkey`

*Spatial*: `scale`, `crop`, `pad`, `overlay`, `rotate`, `hflip`, `vflip`, `transpose`, `zoompan`

*Blur & Sharpen*: `unsharp`, `gblur`, `avgblur`, `smartblur`, `boxblur`

*Noise & Grain*: `noise`, `hqdn3d`, `nlmeans`, `vaguedenoiser`

*Compositing*: `blend`, `mix`, `overlay`, `alphamerge`, `alphaextract`, `colorkey`, `chromakey`

*Analysis & Scopes*: `histogram`, `waveform`, `vectorscope`, `showinfo`

*Utility*: `trim`, `setpts`, `fps`, `format`, `split`, `null`, `copy`, `setsar`, `drawtext`, `drawbox`

*Temporal*: `minterpolate`, `tblend`, `framestep`, `reverse`

Example entry format:
```markdown
### `eq` — Brightness, contrast, saturation, gamma

**Options:** `brightness` (-1.0–1.0, default 0), `contrast` (-1000–1000, default 1), `saturation` (0–3, default 1), `gamma` (0.1–10, default 1)

```bash
ffmpeg -i in.mp4 -vf "eq=brightness=0.05:contrast=1.2:saturation=1.3" out.mp4
```
```

- [ ] **Step 3: Commit**

```bash
cd ~/code/claude-skills
git add skills/ffmpeg/references/filters-reference.md
git commit -m "feat: add filters reference (~50 filters by category)"
```

---

## Chunk 4: Encoding & Formats Reference

**Files:**
- Create: `skills/ffmpeg/references/encoding-formats.md`

- [ ] **Step 1: Gather encoder/format info**

```bash
ffmpeg -encoders 2>&1 | grep -E "^\s+V" | head -40
ffmpeg -h encoder=libx264 2>&1 | head -40
ffmpeg -h encoder=libx265 2>&1 | head -40
ffmpeg -h encoder=prores_ks 2>&1 | head -30
ffmpeg -h encoder=libsvtav1 2>&1 | head -30
ffmpeg -pix_fmts 2>&1 | grep -E "^IO" | head -20
```

- [ ] **Step 2: Write encoding-formats.md**

Create `skills/ffmpeg/references/encoding-formats.md` with:

**Section: Choosing a Codec**

| Use case | Codec | Container |
|---|---|---|
| Web delivery | `libx264` | `.mp4` |
| High quality web | `libx265` | `.mp4` |
| Next-gen web | `libsvtav1` | `.mp4`/`.webm` |
| Editing intermediate | `prores_ks` | `.mov` |
| Lossless archive | `ffv1` | `.mkv` |
| Lossless fast | `huffyuv` / `utvideo` | `.mkv` |
| Image sequence | `png` / `dpx` | directory |

**Section: H.264 (libx264)**
```bash
# CRF mode (quality-based, 0=lossless, 51=worst, 18-23 typical)
ffmpeg -i in.mp4 -c:v libx264 -crf 18 -preset slow -c:a copy out.mp4

# Bitrate mode
ffmpeg -i in.mp4 -c:v libx264 -b:v 5M -c:a copy out.mp4

# Pixel format for compatibility (many players require yuv420p)
ffmpeg -i in.mp4 -c:v libx264 -crf 18 -pix_fmt yuv420p out.mp4
```

**Section: H.265 (libx265)**
```bash
ffmpeg -i in.mp4 -c:v libx265 -crf 24 -preset slow -c:a copy out.mp4
# CRF 24-28 roughly matches x264 CRF 18-23 in quality
```

**Section: AV1 (libsvtav1)**
```bash
ffmpeg -i in.mp4 -c:v libsvtav1 -crf 35 -b:v 0 -c:a copy out.mp4
# Lower CRF = higher quality; 30-45 typical range
```

**Section: ProRes (prores_ks)**
```bash
# Profile: 0=proxy, 1=LT, 2=standard, 3=HQ, 4=4444, 5=4444XQ
ffmpeg -i in.mp4 -c:v prores_ks -profile:v 3 -c:a pcm_s16le out.mov
```

**Section: Lossless**
```bash
# FFV1 lossless (archival)
ffmpeg -i in.mp4 -c:v ffv1 -c:a flac out.mkv

# Lossless H.264
ffmpeg -i in.mp4 -c:v libx264 -crf 0 -preset ultrafast out.mp4
```

**Section: Hardware Acceleration (macOS VideoToolbox)**
```bash
# H.264 hardware encode (macOS)
ffmpeg -i in.mp4 -c:v h264_videotoolbox -b:v 6M out.mp4

# H.265 hardware encode
ffmpeg -i in.mp4 -c:v hevc_videotoolbox -b:v 4M out.mp4
```

**Section: Pixel Formats**
```bash
# List formats
ffmpeg -pix_fmts

# Convert pixel format
ffmpeg -i in.mp4 -vf "format=rgb24" out.mp4

# Common formats:
# yuv420p — standard for web/player compatibility
# yuv444p — full chroma, better for grading
# rgb24   — required by many filters (LUTs, some color ops)
# rgba    — rgb24 + alpha
```

**Section: Image Sequences**
```bash
# Export to PNG sequence
ffmpeg -i in.mp4 frames/frame_%04d.png

# Import PNG sequence
ffmpeg -framerate 24 -i frames/frame_%04d.png -c:v libx264 -pix_fmt yuv420p out.mp4

# Single frame extraction
ffmpeg -i in.mp4 -ss 00:01:23 -frames:v 1 frame.png
```

- [ ] **Step 3: Commit**

```bash
cd ~/code/claude-skills
git add skills/ffmpeg/references/encoding-formats.md
git commit -m "feat: add encoding-formats reference (codecs, quality, hardware accel)"
```

---

## Chunk 5: Stream Manipulation and Audio References

**Files:**
- Create: `skills/ffmpeg/references/stream-manipulation.md`
- Create: `skills/ffmpeg/references/audio.md`

- [ ] **Step 1: Gather stream/audio help**

```bash
ffmpeg -h filter=loudnorm 2>&1 | head -30
ffmpeg -h filter=aresample 2>&1 | head -20
ffmpeg -h filter=equalizer 2>&1 | head -20
ffmpeg -h filter=amix 2>&1 | head -20
ffmpeg -h encoder=aac 2>&1 | head -20
ffmpeg -h encoder=libopus 2>&1 | head -20
```

- [ ] **Step 2: Write stream-manipulation.md**

Create `skills/ffmpeg/references/stream-manipulation.md`:

**Section: Trimming**
```bash
# Fast trim (keyframe-accurate, may have slight imprecision at start)
ffmpeg -ss 00:00:10 -to 00:00:30 -i in.mp4 -c copy out.mp4

# Precise trim (re-encodes to exact frame)
ffmpeg -i in.mp4 -ss 00:00:10 -to 00:00:30 out.mp4

# By duration
ffmpeg -ss 00:00:10 -i in.mp4 -t 20 -c copy out.mp4
```

**Section: Concatenation**
```bash
# Concat demuxer (same codec, no re-encode)
# Create filelist.txt:
#   file 'part1.mp4'
#   file 'part2.mp4'
ffmpeg -f concat -safe 0 -i filelist.txt -c copy output.mp4

# Concat filter (different formats, re-encodes)
ffmpeg -i part1.mp4 -i part2.mp4 \
  -filter_complex "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1" \
  output.mp4
```

**Section: Stream Mapping**
```bash
# Select specific streams
ffmpeg -i in.mp4 -map 0:v:0 -map 0:a:1 -c copy out.mp4
# 0:v:0 = first input, video, first video stream
# 0:a:1 = first input, audio, second audio stream

# Copy video, re-encode audio
ffmpeg -i in.mp4 -c:v copy -c:a aac out.mp4

# Strip audio
ffmpeg -i in.mp4 -c:v copy -an out.mp4

# Strip video (audio only)
ffmpeg -i in.mp4 -vn -c:a copy out.aac
```

**Section: Muxing Multiple Inputs**
```bash
# Combine video from one file, audio from another
ffmpeg -i video.mp4 -i audio.wav -c:v copy -c:a aac -map 0:v -map 1:a out.mp4

# Add a subtitle track
ffmpeg -i video.mp4 -i subs.srt -c copy -c:s mov_text out.mp4
```

**Section: Metadata**
```bash
# Write metadata
ffmpeg -i in.mp4 -metadata title="My Video" -metadata artist="Me" -c copy out.mp4

# Copy metadata from one file to another
ffmpeg -i in.mp4 -i meta_source.mp4 -map_metadata 1 -c copy out.mp4

# Strip all metadata
ffmpeg -i in.mp4 -map_metadata -1 -c copy out.mp4
```

**Section: Frame Rate & Speed**
```bash
# Change frame rate (drop/duplicate frames)
ffmpeg -i in.mp4 -vf "fps=30" out.mp4

# Speed up 2x (video + audio)
ffmpeg -i in.mp4 -vf "setpts=0.5*PTS" -af "atempo=2.0" out.mp4

# Slow down 0.5x
ffmpeg -i in.mp4 -vf "setpts=2.0*PTS" -af "atempo=0.5" out.mp4
```

- [ ] **Step 3: Write audio.md**

Create `skills/ffmpeg/references/audio.md`:

**Section: Loudness Normalization (loudnorm)**
```bash
# Two-pass loudness normalization (EBU R128, -23 LUFS)
# Pass 1: measure
ffmpeg -i in.mp4 -af "loudnorm=print_format=json" -f null - 2>&1 | tail -20

# Pass 2: apply with measured values
ffmpeg -i in.mp4 -af \
  "loudnorm=I=-23:TP=-2:LRA=11:measured_I=-18:measured_TP=-1:measured_LRA=8:measured_thresh=-28:offset=0.5:linear=true" \
  out.mp4

# Single-pass (less accurate)
ffmpeg -i in.mp4 -af "loudnorm" out.mp4
```

**Section: Volume**
```bash
# Adjust volume in dB
ffmpeg -i in.mp4 -af "volume=6dB" out.mp4

# Adjust by multiplier
ffmpeg -i in.mp4 -af "volume=0.5" out.mp4
```

**Section: Equalization**
```bash
# Parametric EQ band
ffmpeg -i in.mp4 -af "equalizer=f=1000:width_type=o:width=2:g=-6" out.mp4
# f=frequency, g=gain (dB), width_type: h=Hz, q=Q, o=octaves

# High-pass filter (remove rumble)
ffmpeg -i in.mp4 -af "highpass=f=80" out.mp4

# Low-pass filter
ffmpeg -i in.mp4 -af "lowpass=f=12000" out.mp4
```

**Section: Mixing Multiple Audio Streams**
```bash
# Mix two audio streams to mono output
ffmpeg -i in1.mp4 -i in2.mp4 \
  -filter_complex "[0:a][1:a]amix=inputs=2:duration=first" \
  -c:v copy out.mp4
```

**Section: Sample Rate & Channels**
```bash
# Resample to 48kHz stereo
ffmpeg -i in.mp4 -af "aresample=48000" -ac 2 out.mp4

# Mono to stereo
ffmpeg -i in.mp4 -ac 2 out.mp4
```

**Section: Audio Codecs**
```bash
# AAC (universal compatibility)
ffmpeg -i in.mp4 -c:a aac -b:a 192k out.mp4

# Opus (best quality/size ratio)
ffmpeg -i in.mp4 -c:a libopus -b:a 128k out.ogg

# FLAC (lossless)
ffmpeg -i in.mp4 -c:a flac out.mkv

# MP3
ffmpeg -i in.mp4 -c:a libmp3lame -q:a 2 out.mp3
# -q:a 0-9, lower = better quality
```

- [ ] **Step 4: Commit**

```bash
cd ~/code/claude-skills
git add skills/ffmpeg/references/stream-manipulation.md skills/ffmpeg/references/audio.md
git commit -m "feat: add stream-manipulation and audio references"
```

---

## Chunk 6: Creative Patterns Reference

**Files:**
- Create: `skills/ffmpeg/references/creative-patterns.md`

This file is hand-crafted (not generated from ffmpeg help output). Content is practical recipes for visual/creative work.

- [ ] **Step 1: Write creative-patterns.md**

Create `skills/ffmpeg/references/creative-patterns.md`:

**Section: haldCLUT End-to-End Workflow**
```bash
# 1. Generate identity CLUT (level 16 = 256x256 PNG)
ffmpeg -f lavfi -i haldclutsrc=16 identity16.png

# 2. Edit identity16.png in any image editor (Photoshop, Affinity, GIMP)
#    Apply your color grade as you would to any image.
#    Export as PNG — must preserve exact dimensions and use RGB (no alpha required).

# 3. Apply the modified CLUT to video
ffmpeg -i input.mp4 -i my_grade.png \
  -filter_complex "[0:v][1:v]haldclut=interp=tetrahedral" \
  -c:v libx264 -crf 18 -pix_fmt yuv420p output.mp4

# 4. Apply to images (batch)
for f in photos/*.jpg; do
  ffmpeg -i "$f" -i my_grade.png \
    -filter_complex "[0:v][1:v]haldclut" \
    "graded_$(basename "$f")"
done
```

**Section: haldCLUT from Programmatically-Generated Sources**

ffmpeg expects a PNG with:
- Dimensions: exactly `(L²) × (L²)` for hald level L (e.g., 256×256 for level 16)
- Pixel format: `rgb24` or `rgba` (not YUV, not 16-bit)
- No ICC profile required, but consistent color space assumed (sRGB)
- Pixel order: row-major, where position encodes input RGB and stored value encodes output RGB

To verify a generated CLUT before applying:
```bash
# Check dimensions and pixel format
ffprobe -v quiet -print_format json -show_streams my_clut.png | jq '.streams[0] | {width, height, pix_fmt}'

# Quick sanity: apply to identity image (should produce a colored gradient)
ffmpeg -f lavfi -i haldclutsrc=16 -i my_clut.png \
  -filter_complex "[0:v][1:v]haldclut" \
  test_output.png
```

**Section: Film Grain**
```bash
# Add film grain (noise filter, temporal = changes per frame)
ffmpeg -i in.mp4 -vf "noise=alls=15:allf=t" out.mp4
# alls=strength (0-100), allf=t (temporal, varies per frame)

# Luminance-only grain (more realistic)
ffmpeg -i in.mp4 -vf "noise=c0s=20:c0f=t" out.mp4
# c0 = luma channel in YUV

# Combine with color grade
ffmpeg -i in.mp4 -i clut.png \
  -filter_complex "[0:v][1:v]haldclut[graded];[graded]noise=alls=12:allf=t" \
  out.mp4
```

**Section: Vignette**
```bash
ffmpeg -i in.mp4 -vf "vignette=PI/4" out.mp4
# Angle controls falloff steepness (0 to PI/2)

# With center offset
ffmpeg -i in.mp4 -vf "vignette=angle=PI/3:x0=w/2:y0=h/2" out.mp4
```

**Section: Halation (soft red glow around highlights)**
```bash
# Simulate halation: blur + blend red channel highlights
ffmpeg -i in.mp4 \
  -filter_complex \
    "[0:v]split[orig][work];
     [work]colorchannelmixer=rr=1:rg=0:rb=0:gr=0:gg=0:gb=0:br=0:bg=0:bb=0[red];
     [red]gblur=sigma=20[blurred];
     [orig][blurred]blend=all_mode=screen:all_opacity=0.3" \
  out.mp4
```

**Section: Film Emulation Pipeline**
```bash
# Full pipeline: color grade + halation + grain + vignette
ffmpeg -i in.mp4 -i film_clut.png \
  -filter_complex \
    "[0:v][1:v]haldclut[graded];
     [graded]split[g1][g2];
     [g2]colorchannelmixer=rr=1:rg=0:rb=0:gr=0:gg=0:gb=0:br=0:bg=0:bb=0[red];
     [red]gblur=sigma=15[halo];
     [g1][halo]blend=all_mode=screen:all_opacity=0.25[haled];
     [haled]noise=alls=12:allf=t[grainy];
     [grainy]vignette=PI/4" \
  -c:v libx264 -crf 18 -pix_fmt yuv420p out.mp4
```

**Section: Glitch Effects**
```bash
# Interlace simulation
ffmpeg -i in.mp4 -vf "interlace=scan=tff" out.mp4

# Datamosh-style: force keyframe distance very high, then re-encode aggressively
ffmpeg -i in.mp4 -c:v libx264 -crf 35 -g 500 -keyint_min 500 -sc_threshold 0 out.mp4

# Color channel shift (chromatic aberration-style)
# blend is two-input only — chain two blend operations
ffmpeg -i in.mp4 \
  -filter_complex \
    "[0:v]split=3[r][g][b];
     [r]colorchannelmixer=rr=1:rg=0:rb=0:gr=0:gg=0:gb=0:br=0:bg=0:bb=0[rc];
     [g]colorchannelmixer=rr=0:rg=0:rb=0:gr=0:gg=1:gb=0:br=0:bg=0:bb=0[gc];
     [b]colorchannelmixer=rr=0:rg=0:rb=0:gr=0:gg=0:gb=0:br=0:bg=0:bb=1[bc];
     [rc]setpts=PTS-0.03/TB[rshift];
     [rshift][gc]blend=all_mode=addition[rg];
     [rg][bc]blend=all_mode=addition" \
  out.mp4
```

**Section: Split-Toning**
```bash
# Teal shadows, orange highlights
ffmpeg -i in.mp4 -vf \
  "colorbalance=ss=-0.1:ms=0:hs=0.1:sb=0.1:mb=0:hb=-0.1" \
  out.mp4
# ss/sb = red/blue shadow shift, hs/hb = red/blue highlight shift

# Using curves for precise split-toning
ffmpeg -i in.mp4 -vf \
  "curves=red='0/0.05 0.5/0.45 1/0.95':blue='0/0.05 0.5/0.55 1/0.95'" \
  out.mp4
```

**Section: Batch Processing**
```bash
# Apply same filter to all MP4s in a directory
for f in input/*.mp4; do
  name=$(basename "${f%.mp4}")
  ffmpeg -i "$f" -vf "eq=saturation=1.4:contrast=1.1" \
    -c:v libx264 -crf 18 -pix_fmt yuv420p \
    "output/${name}_graded.mp4"
done

# Batch apply CLUT
CLUT="my_grade.png"
for f in input/*.mp4; do
  name=$(basename "${f%.mp4}")
  ffmpeg -i "$f" -i "$CLUT" \
    -filter_complex "[0:v][1:v]haldclut" \
    -c:v libx264 -crf 18 -pix_fmt yuv420p \
    "output/${name}_graded.mp4"
done
```

**Section: Generating Test Patterns**
```bash
# SMPTE color bars
ffmpeg -f lavfi -i smptebars=size=1920x1080:rate=1 -frames:v 1 testcard.png

# Gradient (useful for testing LUTs and color ops)
ffmpeg -f lavfi -i gradients=size=256x256 -frames:v 1 gradient.png

# Solid color
ffmpeg -f lavfi -i color=red:size=1920x1080:rate=25 -t 5 red.mp4
```

- [ ] **Step 2: Commit**

```bash
cd ~/code/claude-skills
git add skills/ffmpeg/references/creative-patterns.md
git commit -m "feat: add creative-patterns reference (film emulation, haldCLUT workflows, glitch)"
```

---

## Chunk 7: Maintenance Reference and Refresh Script

**Files:**
- Create: `skills/ffmpeg/references/maintenance.md`
- Create: `skills/ffmpeg/scripts/refresh-check.sh`

- [ ] **Step 1: Write maintenance.md**

Create `skills/ffmpeg/references/maintenance.md`:

```markdown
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

Output saved to `~/.cache/ffmpeg-skill-refresh-<date>.txt`.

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
```

- [ ] **Step 2: Write refresh-check.sh**

Create `skills/ffmpeg/scripts/refresh-check.sh`:

```bash
#!/usr/bin/env bash
set -euo pipefail

DATE=$(date +%Y-%m-%d)
OUTFILE="${HOME}/.cache/ffmpeg-skill-refresh-${DATE}.txt"
mkdir -p "${HOME}/.cache"

echo "=== ffmpeg skill refresh check: ${DATE} ===" > "$OUTFILE"
echo "" >> "$OUTFILE"

run_section() {
  local title="$1"
  shift
  echo "### ${title}" >> "$OUTFILE"
  echo "" >> "$OUTFILE"
  "$@" >> "$OUTFILE" 2>&1 || true
  echo "" >> "$OUTFILE"
}

run_section "VERSION" ffmpeg -version
run_section "ALL FILTERS" ffmpeg -filters
run_section "ALL ENCODERS" ffmpeg -encoders
run_section "ALL DECODERS" ffmpeg -decoders
run_section "ALL FORMATS" ffmpeg -formats

# Key filters to check for option changes
for filter in haldclut lut3d lut1d lut2 colorspace colorbalance curves \
              colorlevels colorchannelmixer colortemperature colormatrix \
              eq noise unsharp gblur blend overlay scale crop pad \
              loudnorm vignette; do
  run_section "FILTER: ${filter}" ffmpeg -h "filter=${filter}"
done

# Key encoders
for encoder in libx264 libx265 libsvtav1 prores_ks ffv1 aac libopus libmp3lame; do
  run_section "ENCODER: ${encoder}" ffmpeg -h "encoder=${encoder}"
done

echo "Refresh check saved to: ${OUTFILE}"
```

- [ ] **Step 3: Make script executable**

```bash
chmod +x ~/code/claude-skills/skills/ffmpeg/scripts/refresh-check.sh
```

- [ ] **Step 4: Test the script runs without errors**

```bash
bash ~/code/claude-skills/skills/ffmpeg/scripts/refresh-check.sh
```

Expected: output file created at `~/.cache/ffmpeg-skill-refresh-<date>.txt`, no errors. Verify:

```bash
ls -lh ~/.cache/ffmpeg-skill-refresh-*.txt
head -20 ~/.cache/ffmpeg-skill-refresh-$(date +%Y-%m-%d).txt
```

- [ ] **Step 5: Commit**

```bash
cd ~/code/claude-skills
git add skills/ffmpeg/references/maintenance.md skills/ffmpeg/scripts/refresh-check.sh
git commit -m "feat: add maintenance reference and refresh-check.sh script"
```

---

## Chunk 8: Symlink and Validation

**Files:**
- Create: symlink `~/.claude/skills/ffmpeg` → `~/code/claude-skills/skills/ffmpeg`

- [ ] **Step 1: Create ~/.claude/skills/ if it doesn't exist**

```bash
mkdir -p ~/.claude/skills
```

- [ ] **Step 2: Check for existing skill at that path**

```bash
ls -la ~/.claude/skills/ffmpeg 2>/dev/null && echo "EXISTS" || echo "not found"
```

If something already exists, inspect before overwriting.

- [ ] **Step 3: Create symlink**

```bash
ln -s ~/code/claude-skills/skills/ffmpeg ~/.claude/skills/ffmpeg
```

- [ ] **Step 4: Verify symlink and skill structure**

```bash
ls -la ~/.claude/skills/ffmpeg
ls ~/.claude/skills/ffmpeg/
ls ~/.claude/skills/ffmpeg/references/
```

Expected: symlink points to repo, all 7 reference files and `scripts/` directory visible.

- [ ] **Step 5: Validate SKILL.md frontmatter manually**

```bash
# Check name field matches directory
head -10 ~/.claude/skills/ffmpeg/SKILL.md
```

Verify:
- `name: ffmpeg` present
- `description` is non-empty
- No TODO markers or placeholder text anywhere in SKILL.md

- [ ] **Step 6: Note skills-ref validation (optional)**

`skills-ref` is not currently installed. If you want to install it for formal validation:

```bash
# Check if available via npm/npx
npx skills-ref validate ~/code/claude-skills/skills/ffmpeg
```

If unavailable, manual validation (step 5) is sufficient.

- [ ] **Step 7: Final commit**

```bash
cd ~/code/claude-skills
git add .
git status  # should be clean after symlink (symlink itself is outside the repo)
# If any uncommitted changes, commit them
git log --oneline | head -10
```

Expected: clean working tree, history shows all chunk commits.

---

## Done

The ffmpeg skill is installed and available. In any Claude Code session, invoke it with:

```
/ffmpeg
```

Or reference it in a project CLAUDE.md:

```markdown
For ffmpeg tasks, use the ffmpeg skill: `~/.claude/skills/ffmpeg`
```

To keep the skill current, run the refresh protocol in `references/maintenance.md` twice yearly or after upgrading ffmpeg.
