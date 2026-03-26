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
