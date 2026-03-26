# Stream Manipulation

## Trimming

### Fast trim (keyframe-accurate, no re-encode)

```bash
ffmpeg -ss 00:00:10 -to 00:00:30 -i in.mp4 -c copy out.mp4
```

Fast trimming seeks to the nearest keyframe. Use this when exact frame accuracy isn't critical.

### Precise trim (re-encodes to exact frame)

```bash
ffmpeg -i in.mp4 -ss 00:00:10 -to 00:00:30 out.mp4
```

Placing `-ss` after `-i` forces frame-accurate trimming by decoding from the beginning, but re-encodes the output. Much slower but gets exact frame boundaries.

### By duration

```bash
ffmpeg -ss 00:00:10 -i in.mp4 -t 20 -c copy out.mp4
```

Use `-t` to specify duration (in seconds) instead of end time.

## Concatenation

### Concat demuxer (same codec, no re-encode)

```bash
# Create filelist.txt with:
file 'part1.mp4'
file 'part2.mp4'
file 'part3.mp4'

ffmpeg -f concat -safe 0 -i filelist.txt -c copy output.mp4
```

The concat demuxer is the fastest method—no re-encoding needed. Both files must have identical codecs and parameters. Use `-safe 0` to allow absolute paths in the filelist.

### Concat filter (different formats, re-encodes)

```bash
ffmpeg -i part1.mp4 -i part2.mp4 \
  -filter_complex "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1" output.mp4
```

The concat filter works with different codecs/formats but requires re-encoding. `n=2` means 2 inputs, `v=1` means 1 video stream per input, `a=1` means 1 audio stream per input.

## Stream Mapping

### Map specific streams

```bash
ffmpeg -i in.mp4 -map 0:v:0 -map 0:a:1 -c copy out.mp4
```

This takes video stream 0 and audio stream 1 from input 0 and copies them without re-encoding.

### Re-encode with stream selection

```bash
ffmpeg -i in.mp4 -c:v copy -c:a aac out.mp4
```

Keep video as-is (copy), re-encode audio to AAC.

### Strip audio

```bash
ffmpeg -i in.mp4 -c:v copy -an out.mp4
```

`-an` tells ffmpeg to ignore all audio streams.

### Strip video

```bash
ffmpeg -i in.mp4 -vn -c:a copy out.aac
```

`-vn` tells ffmpeg to ignore all video streams. Useful for extracting audio only.

## Muxing Multiple Inputs

### Combine video and audio

```bash
ffmpeg -i video.mp4 -i audio.wav -c:v copy -c:a aac -map 0:v -map 1:a out.mp4
```

Takes video from input 0, audio from input 1. `-map` explicitly specifies which stream from which input.

### Combine video with subtitles

```bash
ffmpeg -i video.mp4 -i subs.srt -c copy -c:s mov_text out.mp4
```

Embed subtitle stream using `mov_text` codec (QuickTime-compatible).

## Metadata

### Add metadata tags

```bash
ffmpeg -i in.mp4 -metadata title="My Video" -metadata artist="Me" -c copy out.mp4
```

Common tags: `title`, `artist`, `album`, `date`, `comment`, `genre`.

### Copy metadata from another file

```bash
ffmpeg -i in.mp4 -i meta_source.mp4 -map_metadata 1 -c copy out.mp4
```

`-map_metadata 1` copies all metadata from input 1 to output.

### Strip all metadata

```bash
ffmpeg -i in.mp4 -map_metadata -1 -c copy out.mp4
```

`-map_metadata -1` removes all metadata.

## Frame Rate & Speed

### Change frame rate

```bash
ffmpeg -i in.mp4 -vf "fps=30" out.mp4
```

Re-encodes video with a different frame rate. Use 30, 24, 60, etc.

### 2x speed (both video and audio)

```bash
ffmpeg -i in.mp4 -vf "setpts=0.5*PTS" -af "atempo=2.0" out.mp4
```

- `-vf "setpts=0.5*PTS"` plays video at 2x speed (half the duration)
- `-af "atempo=2.0"` plays audio at 2x speed

Both must be set together for sync.

### 0.5x speed (slow motion)

```bash
ffmpeg -i in.mp4 -vf "setpts=2.0*PTS" -af "atempo=0.5" out.mp4
```

- `-vf "setpts=2.0*PTS"` plays video at 0.5x speed (double the duration)
- `-af "atempo=0.5"` plays audio at 0.5x speed

`atempo` supports 0.5–2.0 range for audio. For slower speeds, use `-af "asetpts=2.0*PTS"` on audio alone and slow video separately.
