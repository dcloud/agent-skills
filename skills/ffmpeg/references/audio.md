# Audio

## Loudness Normalization (loudnorm)

EBU R128 loudness normalization to a standard loudness level (default -24 LUFS, industry standard -23 LUFS).

### Two-pass (most accurate)

**Pass 1: Measure loudness**

```bash
ffmpeg -i in.mp4 -af "loudnorm=print_format=json" -f null - 2>&1 | tail -20
```

This outputs JSON with measured loudness values. Example output:
```json
{
  "measured_I": "-18.5",
  "measured_LRA": "8.2",
  "measured_TP": "-1.3",
  "measured_thresh": "-28.4",
  "offset": "5.1"
}
```

**Pass 2: Apply normalization with measured values**

```bash
ffmpeg -i in.mp4 \
  -af "loudnorm=I=-23:TP=-2:LRA=11:measured_I=-18.5:measured_TP=-1.3:measured_LRA=8.2:measured_thresh=-28.4:offset=5.1:linear=true" \
  out.mp4
```

Two-pass ensures accurate, consistent loudness. `linear=true` applies linear gain instead of dynamic processing for a more transparent result.

### Single-pass (faster, less accurate)

```bash
ffmpeg -i in.mp4 -af "loudnorm" out.mp4
```

Applies loudness normalization in a single pass. Less accurate but useful for quick previews.

## Volume

### By decibels

```bash
ffmpeg -i in.mp4 -af "volume=6dB" out.mp4
```

Positive dB increases volume; negative decreases. Example: `-3dB` reduces volume.

### By ratio (linear)

```bash
ffmpeg -i in.mp4 -af "volume=0.5" out.mp4
```

Multiplies audio by the ratio. `0.5` is half volume, `2.0` is double.

## Equalization

### Peaking EQ at specific frequency

```bash
ffmpeg -i in.mp4 -af "equalizer=f=1000:width_type=o:width=2:g=-6" out.mp4
```

- `f=1000`: Center frequency in Hz
- `width_type=o`: Bandwidth in octaves (alternative: `q` for Q factor)
- `width=2`: Bandwidth value
- `g=-6`: Gain in dB (negative reduces, positive boosts)

### High-pass filter (remove low rumble)

```bash
ffmpeg -i in.mp4 -af "highpass=f=80" out.mp4
```

Removes frequencies below 80 Hz. Useful for removing low-frequency noise or rumble.

### Low-pass filter (remove high noise)

```bash
ffmpeg -i in.mp4 -af "lowpass=f=12000" out.mp4
```

Removes frequencies above 12 kHz. Useful for reducing hiss or high-frequency noise.

## Mixing Multiple Audio Streams

### Mix two or more audio inputs into one

```bash
ffmpeg -i in1.mp4 -i in2.mp4 \
  -filter_complex "[0:a][1:a]amix=inputs=2:duration=first[outa]" \
  -map 0:v -map "[outa]" -c:v copy out.mp4
```

- `[0:a][1:a]`: Input audio streams from each file
- `amix=inputs=2:duration=first`: Mix 2 inputs; `duration=first` matches the duration of the first input; use `shortest` to stop when any input ends
- `-map 0:v -map "[outa]"`: Preserve video from input 0, use mixed audio as output
- `-c:v copy`: Don't re-encode video

Without `-map 0:v -map "[outa]"`, the video won't be included in the output.

## Sample Rate & Channels

### Change sample rate

```bash
ffmpeg -i in.mp4 -af "aresample=48000" out.mp4
```

Resamples audio to 48 kHz. Common values: 44100 (CD), 48000 (video standard), 96000 (high-quality).

### Convert to stereo

```bash
ffmpeg -i in.mp4 -ac 2 out.mp4
```

`-ac 2` forces stereo (2 channels). Use `-ac 1` for mono, `-ac 6` for 5.1 surround, etc.

### Resample and convert channels together

```bash
ffmpeg -i in.mp4 -af "aresample=48000" -ac 2 out.mp4
```

Combines both operations in one pass.

## Audio Codecs

### AAC (universal, MP4-friendly)

```bash
ffmpeg -i in.mp4 -c:a aac -b:a 192k out.mp4
```

- `aac`: Codec name
- `-b:a 192k`: Bitrate (192 kbps). Higher is better quality; 128k for low quality, 256k for high quality.

### Opus (modern, efficient)

```bash
ffmpeg -i in.mp4 -c:a libopus -b:a 128k out.ogg
```

Opus is excellent for streaming; 128k is often equivalent to 192k AAC. Supports variable bitrate (VBR) automatically.

### FLAC (lossless)

```bash
ffmpeg -i in.mp4 -c:a flac out.mkv
```

FLAC is lossless compression. No bitrate setting needed; file size depends on audio complexity.

### MP3 (legacy, widely compatible)

```bash
ffmpeg -i in.mp4 -c:a libmp3lame -q:a 2 out.mp3
```

- `libmp3lame`: MP3 encoder
- `-q:a 2`: Quality scale 0–9 (0 = highest, 9 = lowest). 2 is high quality (~190 kbps equivalent).

Alternative: use `-b:a 192k` instead of `-q:a`.
