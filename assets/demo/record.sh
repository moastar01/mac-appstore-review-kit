#!/usr/bin/env bash
# Re-records the README animations (English + Chinese) from the real scripts.
#
#   assets/demo/record.sh
#
# Needs: vhs (https://github.com/charmbracelet/vhs) with ttyd and Chrome/Chromium,
#        ffmpeg, gifsicle. Writes ../demo.gif, ../demo.mp4, ../demo.zh-CN.gif, ../demo.zh-CN.mp4.
# Everything shown is the real output of skills/appstore-review/scripts/*.py on
# synthetic samples (see setup.sh). Nothing is typed by hand into the output.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
OUT="$HERE/.."
for t in vhs ttyd ffmpeg gifsicle python3; do
  command -v "$t" >/dev/null || { echo "missing tool: $t (see the header of this file)" >&2; exit 2; }
done
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
cd "$HERE"
for L in en zh; do
  case "$L" in en) NAME=demo;; zh) NAME=demo.zh-CN;; esac
  export DEMO="$TMP/work-$L"
  "$HERE/setup.sh" "$DEMO" "$L" >/dev/null
  env -u NO_COLOR vhs -q -o "$TMP/$L.gif" "demo.$L.tape"
  # smaller GIF: 128 colours, same size and speed (no lossy mode: it leaves ghost pixels)
  gifsicle -O3 --colors 128 "$TMP/$L.gif" -o "$OUT/$NAME.gif"
  # MP4 for places that do not play GIFs (H.264, plays everywhere)
  ffmpeg -v error -y -i "$TMP/$L.gif" -movflags +faststart -pix_fmt yuv420p -vf "scale=trunc(iw/2)*2:trunc(ih/2)*2" -c:v libx264 -crf 20 "$OUT/$NAME.mp4"
  ls -l "$OUT/$NAME.gif" "$OUT/$NAME.mp4"
done
