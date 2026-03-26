# Encoding & Formats Reference

## Choosing a Codec

Select a codec based on your use case, balancing quality, file size, compatibility, and encoding speed.

| Use case | Codec | Container |
|----------|-------|-----------|
| Web delivery | `libx264` | `.mp4` |
| High quality web | `libx265` | `.mp4` |
| Next-gen web | `libsvtav1` | `.mp4` / `.webm` |
| Editing intermediate | `prores_ks` | `.mov` |
| Lossless archive | `ffv1` | `.mkv` |
| Lossless fast | `huffyuv` / `utvideo` | `.mkv` |
| Image sequence | `png` / `dpx` | directory |

---

## H.264 (libx264)

H.264 is the most compatible codec for web delivery. It's supported by virtually all players and devices.

### CRF Mode (Recommended for Quality)

Constant Rate Factor (CRF) mode provides quality-based encoding. Range is 0–51, where lower = better quality. Default is 23.

```bash
ffmpeg -i in.mp4 -c:v libx264 -crf 18 -preset slow -c:a copy out.mp4
```

- **CRF 18–23:** High quality (visually lossless)
- **CRF 23–28:** Medium quality (suitable for most content)
- **CRF 28–32:** Lower quality (smaller files, acceptable for web)
- **Preset:** `ultrafast`, `superfast`, `veryfast`, `faster`, `fast`, `medium` (default), `slow`, `slower`, `veryslow`

### Bitrate Mode

Specify a target bitrate instead of quality. Useful when file size matters.

```bash
ffmpeg -i in.mp4 -c:v libx264 -b:v 5M -c:a copy out.mp4
```

### Pixel Format Compatibility

Ensure `yuv420p` output for maximum compatibility with web players and devices.

```bash
ffmpeg -i in.mp4 -c:v libx264 -crf 18 -pix_fmt yuv420p out.mp4
```

---

## H.265 (libx265)

H.265/HEVC offers ~50% better compression than H.264, but has lower device support. Good for archival and high-quality applications.

### CRF Mode

CRF scale is 0–51 (same as x264), but quality mappings differ. **x265 default CRF is 28** (vs 23 for x264), which is why x265 CRF 24–28 gives similar visual quality to x264 CRF 18–23.

```bash
ffmpeg -i in.mp4 -c:v libx265 -crf 24 -preset slow -c:a copy out.mp4
```

**Quality equivalence:**
- x265 CRF 24 ≈ x264 CRF 18–19
- x265 CRF 26 ≈ x264 CRF 21
- x265 CRF 28 ≈ x264 CRF 23

---

## AV1 (libsvtav1)

AV1 is the next-generation codec with excellent compression (~25–30% better than H.265). Encoding is slower, but playback is improving. Use for long-term archival and next-gen web.

```bash
ffmpeg -i in.mp4 -c:v libsvtav1 -crf 35 -b:v 0 -c:a copy out.mp4
```

**Parameters:**
- **CRF:** 0–63 (default 0). Range 20–40 is typical for quality work.
- **`-b:v 0`:** Enable CRF mode; bitrate control is bypassed.
- **Preset:** 0 (slowest, best quality) to 13 (fastest). FFmpeg default is -2 (SVT-AV1 library default sentinel, roughly equivalent to preset 10 — not the slowest quality preset).

**Quality mapping:**
- CRF 20–25: High quality
- CRF 25–35: Medium quality
- CRF 35+: Lower quality / fast encoding

---

## ProRes (prores_ks)

Apple ProRes is ideal for editing workflows and professional intermediates. It's mezzanine codec: larger files, but optimized for fast decoding and color grading.

```bash
ffmpeg -i in.mp4 -c:v prores_ks -profile:v 3 -c:a pcm_s16le out.mov
```

**Profiles:**
- **0 (Proxy):** Lowest bitrate, for offline editing
- **1 (LT):** Light codec, reduced file size
- **2 (Standard):** Standard profile, most common
- **3 (HQ):** High quality (recommended for grading)
- **4 (4444):** Full color + alpha channel
- **5 (4444 XQ):** Extended color gamut + alpha

**Audio codec:** Use `pcm_s16le` or `pcm_s24le` for lossless audio in ProRes workflows.

---

## Lossless

### FFmpeg Video Codec 1 (FFV1)

Lossless codec with good compression. Ideal for archival. Supports variable bitrate encoding.

```bash
ffmpeg -i in.mp4 -c:v ffv1 -c:a flac out.mkv
```

### H.264 Lossless

Lossless H.264 encoding using CRF 0. Fast encoding, compatible with H.264 players.

```bash
ffmpeg -i in.mp4 -c:v libx264 -crf 0 -preset ultrafast out.mp4
```

### Huffyuv & Ut Video

Fast lossless codecs with minimal compression overhead. Use for real-time capture or quick intermediates.

```bash
ffmpeg -i in.mp4 -c:v huffyuv out.mkv
ffmpeg -i in.mp4 -c:v utvideo out.mkv
```

---

## Hardware Acceleration (macOS VideoToolbox)

macOS provides hardware-accelerated H.264 and H.265 encoding via VideoToolbox. Use for faster encoding on supported systems.

```bash
ffmpeg -i in.mp4 -c:v h264_videotoolbox -b:v 6M out.mp4
ffmpeg -i in.mp4 -c:v hevc_videotoolbox -b:v 4M out.mp4
```

**Notes:**
- Much faster than software encoding
- Quality is generally lower than software encoding at equivalent bitrates — suitable for fast exports and proxies, not for quality-critical masters
- Limited tuning options (no CRF mode)
- Use `-b:v` (bitrate) for quality control
- macOS 13+ supports true CBR via `-constant_bit_rate true`

---

## Pixel Formats

Pixel formats define color space and bit depth. Different codecs and filters support different formats.

### List Available Formats

```bash
ffmpeg -pix_fmts
```

### Convert Pixel Format

```bash
ffmpeg -i in.mp4 -vf "format=rgb24" out.mp4
```

### Common Formats

| Format | Channels | Use Case |
|--------|----------|----------|
| `yuv420p` | 4:2:0 | Web, most players (default) |
| `yuv422p` | 4:2:2 | Broadcast, better chroma |
| `yuv444p` | 4:4:4 | Full chroma, professional grading |
| `rgb24` | RGB | Required by many filters |
| `rgba` | RGB + Alpha | RGB with transparency |
| `gray` | Grayscale | B&W, lossless |

**Recommendation:** Use `yuv420p` for web delivery (compatibility). Use `yuv444p` for professional work (color grading, effects).

---

## Image Sequences

Export video to image files or create video from image sequence.

### Video to Image Sequence

```bash
ffmpeg -i in.mp4 frames/frame_%04d.png
```

Creates `frame_0001.png`, `frame_0002.png`, etc.

### Image Sequence to Video

```bash
ffmpeg -framerate 24 -i frames/frame_%04d.png -c:v libx264 -pix_fmt yuv420p out.mp4
```

**Parameters:**
- `-framerate 24`: Set output frame rate (matches the sequence)
- `-i frames/frame_%04d.png`: Input pattern (zero-padded 4-digit frame numbers)

### Extract Single Frame

```bash
ffmpeg -i in.mp4 -ss 00:01:23 -frames:v 1 frame.png
```

**Parameters:**
- `-ss 00:01:23`: Seek to 1 minute 23 seconds
- `-frames:v 1`: Extract only 1 video frame

---

## Quick Reference

| Goal | Command |
|------|---------|
| Web MP4 (fast, compatible) | `ffmpeg -i in.mp4 -c:v libx264 -crf 23 out.mp4` |
| High-quality web | `ffmpeg -i in.mp4 -c:v libx264 -crf 18 -preset slow out.mp4` |
| Next-gen web (AV1) | `ffmpeg -i in.mp4 -c:v libsvtav1 -crf 30 out.mp4` |
| ProRes editing | `ffmpeg -i in.mp4 -c:v prores_ks -profile:v 3 out.mov` |
| Lossless archive | `ffmpeg -i in.mp4 -c:v ffv1 -c:a flac out.mkv` |
| Fast encoding (hardware) | `ffmpeg -i in.mp4 -c:v h264_videotoolbox -b:v 6M out.mp4` |
| Extract frames | `ffmpeg -i in.mp4 frames/frame_%04d.png` |
