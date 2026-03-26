# Creative Patterns Reference

## haldCLUT End-to-End Workflow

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

## haldCLUT from Programmatically-Generated Sources

ffmpeg expects a PNG with:
- Dimensions: exactly `(L²) × (L²)` for hald level L (e.g., 256×256 for level 16)
- Pixel format: `rgb24` or `rgba` (not YUV, not 16-bit)
- No ICC profile required, but consistent color space assumed (sRGB)
- Pixel order: row-major, where position encodes input RGB and stored value encodes output RGB

To verify a generated CLUT before applying:
```bash
# Check dimensions and pixel format
ffprobe -v quiet -print_format json -show_streams my_clut.png | jq '.streams[0] | {width, height, pix_fmt}'

# Quick sanity: apply to identity image (should produce a colored gradient, not a blank)
ffmpeg -f lavfi -i haldclutsrc=16 -i my_clut.png \
  -filter_complex "[0:v][1:v]haldclut" \
  test_output.png
```

## Film Grain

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

## Vignette

```bash
ffmpeg -i in.mp4 -vf "vignette=PI/4" out.mp4
# Angle controls falloff steepness (0 to PI/2)

# With center offset
ffmpeg -i in.mp4 -vf "vignette=angle=PI/3:x0=w/2:y0=h/2" out.mp4
```

## Halation (soft red glow around highlights)

```bash
# Simulate halation: blur and screen-blend the red channel
ffmpeg -i in.mp4 \
  -filter_complex \
    "[0:v]split[orig][work];
     [work]colorchannelmixer=rr=1:rg=0:rb=0:gr=0:gg=0:gb=0:br=0:bg=0:bb=0[red];
     [red]gblur=sigma=20[blurred];
     [orig][blurred]blend=all_mode=screen:all_opacity=0.3" \
  out.mp4
```

## Film Emulation Pipeline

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

## Glitch Effects

```bash
# Interlace simulation
ffmpeg -i in.mp4 -vf "interlace=scan=tff" out.mp4

# Datamosh-style: force keyframe distance very high, re-encode aggressively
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

## Split-Toning

```bash
# Teal shadows, orange highlights (using colorbalance with {channel}{range} format: rs=red shadows, rh=red highlights, gs=green shadows, bm=blue midtones, etc.)
ffmpeg -i in.mp4 -vf \
  "colorbalance=rs=-0.1:bs=0.1:rh=0.1:bh=-0.1" \
  out.mp4

# Using curves for precise split-toning
ffmpeg -i in.mp4 -vf \
  "curves=red='0/0.05 0.5/0.45 1/0.95':blue='0/0.05 0.5/0.55 1/0.95'" \
  out.mp4
```

## Batch Processing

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

## Generating Test Patterns

```bash
# SMPTE color bars
ffmpeg -f lavfi -i smptebars=size=1920x1080:rate=1 -frames:v 1 testcard.png

# Gradient (useful for testing LUTs and color ops)
ffmpeg -f lavfi -i gradients=size=256x256 -frames:v 1 gradient.png

# Solid color
ffmpeg -f lavfi -i color=red:size=1920x1080:rate=25 -t 5 red.mp4
```
