# FFmpeg Filters Reference

Verified against ffmpeg 8.1 (Homebrew, Apple Silicon). Filters are organized by category.

**Skipped (not available in this build):**
- `vaguedenoiser` — not present (GPL-only filter removed in recent builds)
- `mix` — not present (use `blend` or `amix` for audio mixing)
- `framestep` — not present (use `select` filter instead: `select='not(mod(n,2))'`)
- `drawtext` — not present (requires `--enable-libfreetype` at build time)

---

## Color & Tone

### `eq` — Brightness, contrast, saturation, gamma

**Options:** `brightness` (string expr, default "0.0"), `contrast` (string expr, default "1.0"), `saturation` (string expr, default "1.0"), `gamma` (string expr, default "1.0"), `gamma_r/gamma_g/gamma_b` (per-channel gamma, default "1.0"), `gamma_weight` (string expr, default "1.0" — reduces gamma effect on highlights)

All options accept expressions and support timeline (`enable=`).

```bash
ffmpeg -i in.mp4 -vf "eq=brightness=0.05:contrast=1.2:saturation=1.3:gamma=0.95" out.mp4
```

---

### `curves` — Tone curve adjustment per channel

**Options:** `preset` (none, color_negative, cross_process, darker, increase_contrast, lighter, linear_contrast, medium_contrast, negative, strong_contrast, vintage), `master` (string, "x/y" control points), `red`, `green`, `blue` (channel-specific curves)

```bash
# Lift shadows, roll off highlights (cinematic S-curve on master)
ffmpeg -i in.mp4 -vf "curves=master='0/0.05 0.5/0.5 1/0.95'" out.mp4

# Use a preset
ffmpeg -i in.mp4 -vf "curves=preset=cross_process" out.mp4
```

---

### `colorbalance` — Shadows/midtones/highlights RGB shift

**Options:** `rs/gs/bs` (shadows: -1–1, default 0), `rm/gm/bm` (midtones: -1–1, default 0), `rh/gh/bh` (highlights: -1–1, default 0), `pl` (preserve lightness, boolean, default false)

```bash
ffmpeg -i in.mp4 -vf "colorbalance=rs=-0.1:bs=0.1:gh=0.05" out.mp4
```

---

### `colorlevels` — Input/output black and white point per channel

**Options:** `rimin/gimin/bimin` (input black point: -1–1, default 0), `rimax/gimax/bimax` (input white point: -1–1, default 1), `romin/gomin/bomin` (output black point: 0–1, default 0), `romax/gomax/bomax` (output white point: 0–1, default 1), `preserve` (0=none, 1=lum, 2=max, 3=avg, 4=sum, 5=nrm, 6=pwr — controls color preservation during adjustment)

```bash
# Expand contrast: clip bottom 5% and top 5%
ffmpeg -i in.mp4 -vf "colorlevels=rimin=0.05:gimin=0.05:bimin=0.05:rimax=0.95:gimax=0.95:bimax=0.95" out.mp4
```

---

### `colorchannelmixer` — Mix RGB channels into each other

**Options:** Matrix of `rr/rg/rb/ra`, `gr/gg/gb/ga`, `br/bg/bb/ba` (each -2–2, default identity matrix)

```bash
# Desaturate by mixing channels (luminosity weights)
ffmpeg -i in.mp4 -vf "colorchannelmixer=rr=0.299:rg=0.587:rb=0.114:gr=0.299:gg=0.587:gb=0.114:br=0.299:bg=0.587:bb=0.114" out.mp4
```

---

### `colortemperature` — Adjust color temperature in Kelvin

**Options:** `temperature` (1000–40000 K, default 6500), `mix` (0–1, default 1), `pl` (preserve lightness, float 0–1, default 0)

```bash
# Warm the image to 4000K (golden hour feel)
ffmpeg -i in.mp4 -vf "colortemperature=temperature=4000" out.mp4

# Cool the image to 9000K, blended 70%
ffmpeg -i in.mp4 -vf "colortemperature=temperature=9000:mix=0.7" out.mp4
```

---

### `colorcontrast` — Adjust contrast between RGB opponent pairs

**Options:** `rc` (red-cyan contrast: -1–1, default 0), `gm` (green-magenta: -1–1, default 0), `by` (blue-yellow: -1–1, default 0), `rcw/gmw/byw` (weights: 0–1), `pl` (preserve lightness: 0–1, default 0)

```bash
ffmpeg -i in.mp4 -vf "colorcontrast=rc=0.2:gm=-0.1:by=0.1" out.mp4
```

---

### `colorize` — Overlay a solid hue on the image

**Options:** `hue` (0–360, default 0), `saturation` (0–1, default 0.5), `lightness` (0–1, default 0.5), `mix` (source lightness blend: 0–1, default 1)

```bash
# Sepia tone: warm hue, low saturation, preserve luminance
ffmpeg -i in.mp4 -vf "colorize=hue=30:saturation=0.4:lightness=0.5:mix=0.8" out.mp4
```

---

### `chromahold` — Keep one color range, desaturate the rest

**Options:** `color` (color name or hex, default "black"), `similarity` (0.00001–1, default 0.01), `blend` (0–1, default 0)

```bash
# Keep only reds, turn everything else gray
ffmpeg -i in.mp4 -vf "chromahold=color=red:similarity=0.15" out.mp4
```

---

## Spatial

### `scale` — Resize video

**Options:** `w`/`width` (string expr), `h`/`height` (string expr), `flags` (scaling algorithm string)

Common expressions: `iw/2` (half input width), `-1` (auto-calculate to preserve AR), `-2` (auto-calculate, force even number)

```bash
# Scale to 1280 wide, auto height preserving AR
ffmpeg -i in.mp4 -vf "scale=1280:-2" out.mp4

# Scale to 1920x1080, high quality Lanczos
ffmpeg -i in.mp4 -vf "scale=1920:1080:flags=lanczos" out.mp4

# Scale to half size
ffmpeg -i in.mp4 -vf "scale=iw/2:ih/2" out.mp4
```

---

### `crop` — Crop a region from the video

**Options:** `w`/`out_w` (string expr, default "iw"), `h`/`out_h` (string expr, default "ih"), `x` (string expr, default centered), `y` (string expr, default centered)

```bash
# Crop to 1280x720, centered
ffmpeg -i in.mp4 -vf "crop=1280:720" out.mp4

# Crop left half
ffmpeg -i in.mp4 -vf "crop=iw/2:ih:0:0" out.mp4
```

---

### `pad` — Add padding around the video

**Options:** `w`/`width` (string expr, default "iw"), `h`/`height` (string expr, default "ih"), `x` (offset, default "0"), `y` (offset, default "0"), `color` (default "black")

```bash
# Letterbox 16:9 content to fit 1920x1080 without cropping
ffmpeg -i in.mp4 -vf "pad=1920:1080:(ow-iw)/2:(oh-ih)/2:black" out.mp4

# Add 50px black border on all sides
ffmpeg -i in.mp4 -vf "pad=iw+100:ih+100:50:50" out.mp4
```

---

### `rotate` — Rotate by an arbitrary angle

**Options:** `angle`/`a` (radians expression, default "0"), `out_w`/`ow` (default "iw"), `out_h`/`oh` (default "ih"), `fillcolor` (default "black")

```bash
# Rotate 45 degrees (π/4 radians), expand canvas
ffmpeg -i in.mp4 -vf "rotate=PI/4:ow=hypot(iw,ih):oh=ow:fillcolor=black" out.mp4

# Slow continuous rotation
ffmpeg -i in.mp4 -vf "rotate=t*0.5" out.mp4
```

---

### `hflip` — Horizontal mirror flip

No options. Simply mirrors left-right.

```bash
ffmpeg -i in.mp4 -vf "hflip" out.mp4
```

---

### `vflip` — Vertical flip (upside down)

No options.

```bash
ffmpeg -i in.mp4 -vf "vflip" out.mp4
```

---

### `transpose` — Rotate 90° with optional flip

**Options:** `dir` (cclock_flip=0, clock=1, cclock=2, clock_flip=3, default cclock_flip), `passthrough` (none, portrait, landscape)

```bash
# Rotate 90° clockwise (standard portrait-to-landscape fix)
ffmpeg -i in.mp4 -vf "transpose=1" out.mp4

# Rotate 90° counter-clockwise
ffmpeg -i in.mp4 -vf "transpose=2" out.mp4
```

---

### `zoompan` — Ken Burns zoom and pan effect

**Options:** `zoom`/`z` (expression, default "1"), `x`/`y` (position expressions, default "0"), `d` (duration in frames, default "90"), `s` (output size, default "hd720"), `fps` (output fps, default "25")

```bash
# Slow zoom from 1x to 1.5x over 5 seconds at 25fps
ffmpeg -i in.jpg -vf "zoompan=z='min(zoom+0.0015,1.5)':d=125:s=1280x720:fps=25" -t 5 out.mp4
```

> **Note:** `overlay` is in the Compositing section below; see cross-reference there.

---

## Blur & Sharpen

### `unsharp` — Sharpen or blur via unsharp mask

**Options:** `lx`/`luma_msize_x` (kernel width: 3–23, default 5), `ly`/`luma_msize_y` (kernel height: 3–23, default 5), `la`/`luma_amount` (strength: -2–5, default 1.0), `cx`/`chroma_msize_x`, `cy`/`chroma_msize_y`, `ca`/`chroma_amount`

Positive `luma_amount` = sharpen, negative = blur.

```bash
# Gentle sharpening
ffmpeg -i in.mp4 -vf "unsharp=lx=5:ly=5:la=1.5" out.mp4

# Blur only luma
ffmpeg -i in.mp4 -vf "unsharp=lx=13:ly=13:la=-2" out.mp4
```

---

### `gblur` — Gaussian blur

**Options:** `sigma` (0–1024, default 0.5), `sigmaV` (-1 to 1024, default -1 where -1 means same as sigma — enables asymmetric vertical blur), `steps` (1–6, default 1), `planes` (bitmask, default 15)

```bash
ffmpeg -i in.mp4 -vf "gblur=sigma=5" out.mp4
```

---

### `avgblur` — Box/average blur

**Options:** `sizeX` (1–1024, default 1), `sizeY` (0 = same as X, default 0), `planes` (default 15)

```bash
ffmpeg -i in.mp4 -vf "avgblur=sizeX=10" out.mp4
```

---

### `smartblur` — Blur without affecting edges

**Options:** `lr`/`luma_radius` (0.1–5, default 1), `luma_strength`/`ls` (-1–1, default 1), `luma_threshold`/`lt` (-30–30, default 0), `cr`/`chroma_radius`, `chroma_strength`, `chroma_threshold`

Strength 1.0 = max blur, -1.0 = max sharpen. Threshold limits effect to smooth regions.

```bash
# Smooth skin without blurring edges
ffmpeg -i in.mp4 -vf "smartblur=lr=1.5:luma_strength=0.8:luma_threshold=10" out.mp4
```

---

### `boxblur` — Box blur with configurable power

**Options:** `lr`/`luma_radius` (string expr, default "2"), `luma_power` (0–INT_MAX, default 2), `cr`/`chroma_radius`, `chroma_power`, `ar`/`alpha_radius`, `alpha_power`

```bash
ffmpeg -i in.mp4 -vf "boxblur=luma_radius=5:luma_power=1" out.mp4
```

---

## Noise & Grain

### `noise` — Add synthetic noise/grain

**Options (per component — use `all_*` to set all at once):**
- `all_strength`/`alls` (0–100, default 0)
- `all_flags`/`allf` (flags: `a`=averaged, `p`=pattern, `t`=temporal, `u`=uniform)
- Per-component variants: `c0_strength`, `c1_strength`, etc.

```bash
# Subtle film grain (temporal, uniform)
ffmpeg -i in.mp4 -vf "noise=alls=8:allf=t+u" out.mp4

# Heavy noise on luma only
ffmpeg -i in.mp4 -vf "noise=c0_strength=40:c0_flags=u:c1_strength=0:c2_strength=0" out.mp4
```

---

### `hqdn3d` — High quality 3D denoiser

**Options:** `luma_spatial` (double, default 0), `chroma_spatial` (double, default 0), `luma_tmp` (temporal luma, default 0), `chroma_tmp` (temporal chroma, default 0)

Shorthand positional: `hqdn3d=luma_spatial:chroma_spatial:luma_tmp:chroma_tmp`

```bash
# Moderate denoise
ffmpeg -i in.mp4 -vf "hqdn3d=4:3:6:4.5" out.mp4
```

---

### `nlmeans` — Non-local means denoiser (high quality, slow)

**Options:** `s` (denoising strength: 1–30, default 1), `p` (patch size in pixels, default 7), `pc` (chroma patch size, default 0 = same as p), `r` (research window, default 15)

```bash
ffmpeg -i in.mp4 -vf "nlmeans=s=4:p=7:r=15" out.mp4
```

---

## Compositing

### `overlay` — Place one video on top of another

Two inputs: `main` (background) and `overlay` (foreground).

**Options:** `x` (string expr, default "0"), `y` (string expr, default "0"), `eof_action` (repeat/endall/pass), `eval` (init/frame), `shortest` (boolean), `format` (yuv420/yuv422/yuv444/rgb/gbrp/auto)

```bash
# Overlay a watermark PNG at top-right, 10px from edge
ffmpeg -i video.mp4 -i watermark.png -filter_complex \
  "overlay=W-w-10:10" out.mp4

# Picture-in-picture: small clip at bottom-right
ffmpeg -i main.mp4 -i pip.mp4 -filter_complex \
  "[1:v]scale=320:-1[pip];[0:v][pip]overlay=W-w-20:H-h-20" out.mp4
```

> Also used for spatial positioning — see Spatial section for basic usage.

---

### `blend` — Blend two video inputs with a blend mode

Two inputs: `top` and `bottom`.

**Options:** `all_mode` (blend mode applied to all channels), `all_opacity` (0–1), `all_expr` (custom expression)

Blend modes: `normal`, `addition`, `average`, `burn`, `darken`, `difference`, `divide`, `dodge`, `exclusion`, `freeze`, `hardlight`, `hardmix`, `lighten`, `linearlight`, `multiply`, `negation`, `overlay`, `phoenix`, `pinlight`, `reflect`, `screen`, `softlight`, `subtract`, `vivid`, `grainmerge`, `grainextract`

```bash
# Screen blend for light leak effect
ffmpeg -i base.mp4 -i lightleak.mp4 -filter_complex \
  "blend=all_mode=screen:all_opacity=0.6" out.mp4

# Difference blend for visual change detection
ffmpeg -i before.mp4 -i after.mp4 -filter_complex \
  "blend=all_mode=difference" out.mp4
```

---

### `alphamerge` — Combine video with an alpha matte

Two inputs: `main` (video) and `alpha` (grayscale matte — white = opaque, black = transparent).

No options (uses framesync defaults for sync).

```bash
ffmpeg -i video.mp4 -i matte.mp4 -filter_complex \
  "[0:v][1:v]alphamerge" -c:v prores_ks -profile:v 4444 out.mov
```

---

### `alphaextract` — Extract alpha channel as grayscale

No options. Outputs the alpha channel as a luminance image.

```bash
ffmpeg -i input_with_alpha.mov -vf "alphaextract" alpha_matte.mp4
```

---

### `colorkey` — Key a color to transparency (RGB-based)

**Options:** `color` (color name or hex, default "black"), `similarity` (0.00001–1, default 0.01), `blend` (edge softness: 0–1, default 0)

Outputs RGBA; use with `overlay` to composite over a new background.

```bash
# Green screen key, composite over background
ffmpeg -i greenscreen.mp4 -i background.mp4 -filter_complex \
  "[0:v]colorkey=color=0x00FF00:similarity=0.15:blend=0.1[fg]; \
   [1:v][fg]overlay" out.mp4
```

> Also cross-referenced in Color & Tone for selective color effects.

---

### `chromakey` — Key a color to transparency (YUV-based)

**Options:** `color` (color name or hex, default "black"), `similarity` (0.00001–1, default 0.01), `blend` (0–1, default 0), `yuv` (interpret color as YUV, boolean, default false)

Prefer `chromakey` over `colorkey` for green/blue screen work — YUV comparison matches camera color space better.

```bash
ffmpeg -i greenscreen.mp4 -i background.mp4 -filter_complex \
  "[0:v]chromakey=color=green:similarity=0.1:blend=0.05[fg]; \
   [1:v][fg]overlay" out.mp4
```

---

## Analysis & Scopes

### `histogram` — Draw a luminance/color histogram

**Options:** `level_height` (50–2048, default 200), `scale_height` (0–40, default 12), `display_mode`/`d` (overlay/parade/stack, default stack), `levels_mode` (linear/logarithmic), `components` (bitmask), `fgopacity`, `bgopacity`

```bash
# Show histogram stacked above the video
ffmpeg -i in.mp4 -vf "histogram" -frames:v 1 histogram.png
```

---

### `waveform` — Waveform monitor (luminance or color)

**Options:** `mode`/`m` (row/column, default column), `intensity`/`i` (0–1, default 0.04), `mirror`/`r` (boolean, default true), `display` (overlay/parade/stack, default stack), `components`, `envelope`, `filter`, `graticule`, `opacity`, `flags`, `scale`, `bgcolor`, `tint0`, `tint1`

```bash
# Full-width waveform of input
ffmpeg -i in.mp4 -vf "waveform" -frames:v 1 waveform.png

# Parade mode (R G B separately)
ffmpeg -i in.mp4 -vf "waveform=display=parade:components=7" -frames:v 1 parade.png
```

---

### `vectorscope` — Chroma vectorscope

**Options:** `mode`/`m` (gray/tint/color/color2/color3/color4/color5, default gray), `x`/`y` (component to use on each axis), `intensity`/`i`, `envelope`, `graticule`, `opacity`, `flags`, `bgopacity`, `lthreshold`, `hthreshold`, `colorspace`, `tint0`, `tint1`

```bash
ffmpeg -i in.mp4 -vf "vectorscope=mode=color3" -frames:v 1 vectorscope.png
```

---

### `showinfo` — Print per-frame metadata to stderr

No significant options. Outputs frame number, PTS, type, checksum, and more.

```bash
# Useful for debugging — pipe stderr to see output
ffmpeg -i in.mp4 -vf "showinfo" -f null - 2>&1 | head -20
```

---

## Utility

### `trim` — Extract a time range from the video

**Options:** `start` (duration), `end` (duration), `start_pts` (int), `end_pts` (int), `duration` (duration), `start_frame` (int), `end_frame` (int)

Note: `trim` selects the range but does not reset timestamps. Follow with `setpts=PTS-STARTPTS` to normalize.

```bash
# Extract seconds 10–20
ffmpeg -i in.mp4 -vf "trim=start=10:end=20,setpts=PTS-STARTPTS" out.mp4
```

---

### `setpts` — Modify frame timestamps (speed/timing control)

**Options:** `expr` (timestamp expression, default "PTS")

Key variables: `PTS` (current pts), `STARTPTS` (first frame pts), `TB` (timebase), `N` (frame number), `FR` (frame rate), `T` (time in seconds)

```bash
# 2x speed (halve timestamps)
ffmpeg -i in.mp4 -vf "setpts=0.5*PTS" out.mp4

# 0.5x speed (double timestamps — slow motion)
ffmpeg -i in.mp4 -vf "setpts=2.0*PTS" out.mp4

# Reset timestamps to 0 (after trim)
ffmpeg -i in.mp4 -vf "trim=10:20,setpts=PTS-STARTPTS" out.mp4
```

---

### `fps` — Force a constant output frame rate

**Options:** `fps` (string, default "25"), `start_time` (double), `round` (near/zero/inf/down/up/near), `eof_action` (round/pass)

```bash
ffmpeg -i in.mp4 -vf "fps=24000/1001" out.mp4
ffmpeg -i in.mp4 -vf "fps=30" out.mp4
```

---

### `format` — Convert pixel format

**Options:** `pix_fmts` (pipe-separated list)

```bash
# Convert to yuv420p (required for most web delivery)
ffmpeg -i in.mp4 -vf "format=yuv420p" out.mp4

# Force to RGB24 for processing
ffmpeg -i in.mp4 -vf "format=rgb24" out.mp4
```

---

### `split` — Duplicate a stream to N outputs

**Options:** `outputs` (int, default 2)

Used in filtergraph to fan out one stream into multiple processing branches.

```bash
# Apply two different filters to the same source
ffmpeg -i in.mp4 -filter_complex \
  "[0:v]split=2[a][b]; \
   [a]eq=brightness=0.1[bright]; \
   [b]eq=saturation=0[gray]" \
  -map "[bright]" bright.mp4 -map "[gray]" gray.mp4
```

---

### `setsar` — Set sample aspect ratio

**Options:** `sar`/`ratio`/`r` (string expr, default "0"), `max` (max denominator)

```bash
# Set square pixels (1:1 SAR)
ffmpeg -i in.mp4 -vf "setsar=1:1" out.mp4
```

---

### `drawbox` — Draw a colored rectangle

**Options:** `x`/`y` (string expr, default "0"), `w`/`width` (string expr), `h`/`height` (string expr), `color`/`c` (default "black"), `thickness`/`t` (default "3"), `replace` (boolean)

```bash
# Draw a red border 5px thick around the frame
ffmpeg -i in.mp4 -vf "drawbox=x=0:y=0:w=iw:h=ih:color=red:thickness=5" out.mp4

# Filled black box (letterbox top bar)
ffmpeg -i in.mp4 -vf "drawbox=x=0:y=0:w=iw:h=60:color=black:thickness=fill" out.mp4
```

---

### `null` — Pass through unchanged

No options. Used as a no-op placeholder in filtergraphs.

```bash
ffmpeg -i in.mp4 -vf "null" out.mp4
```

---

## Temporal

### `minterpolate` — Motion-compensated frame rate interpolation

**Options:** `fps` (output rate, default "60"), `mi_mode` (dup/blend/mci, default mci), `mc_mode` (obmc/aobmc), `me_mode` (bidir/bilat), `me` (motion estimation algorithm), `mb_size` (macroblock size), `search_param`, `vsbmc`, `scd` (scene change detection: none/fdiff), `scd_threshold`

```bash
# Convert 24fps to 60fps with motion interpolation
ffmpeg -i in.mp4 -vf "minterpolate=fps=60:mi_mode=mci:scd=fdiff" out.mp4
```

---

### `tblend` — Blend consecutive frames together

Same blend modes as `blend`. Operates on a single input stream, blending frame N with frame N-1.

**Options:** `all_mode`, `all_opacity`, `all_expr`, per-component `c0_mode` etc. (same as `blend`)

```bash
# Trail effect: difference blend between consecutive frames
ffmpeg -i in.mp4 -vf "tblend=all_mode=difference" out.mp4

# Frame ghosting / motion blur approximation
ffmpeg -i in.mp4 -vf "tblend=all_mode=average" out.mp4
```

---

### `reverse` — Play clip in reverse

No options. Buffers entire clip in memory — avoid on long files.

```bash
ffmpeg -i in.mp4 -vf "reverse" reversed.mp4
```

---

## Notes

**`framestep` alternative:** To select every Nth frame, use:
```bash
ffmpeg -i in.mp4 -vf "select='not(mod(n,3))',setpts=N/FRAME_RATE/TB" out.mp4
```

**`drawtext` alternative:** This build lacks `libfreetype`. Use `drawbox` for simple annotations, or add text via a PNG overlay with `overlay`.

**Expression variables common across filters:** `iw`/`ih` (input width/height), `ow`/`oh` (output width/height), `n` (frame number), `t` (time in seconds), `W`/`H` (main stream dimensions in overlay context)

**Timeline support:** Filters marked with timeline support (T in `ffmpeg -filters`) accept an `enable=` expression to activate only during specified time ranges:
```bash
-vf "eq=brightness=0.2:enable='between(t,5,10)'"
```
