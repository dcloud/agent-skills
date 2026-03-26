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
