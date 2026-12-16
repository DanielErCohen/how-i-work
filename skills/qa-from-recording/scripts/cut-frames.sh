#!/usr/bin/env bash
# Cut a screen recording into one half-size JPEG per second and list the busy windows.
# Usage: cut-frames.sh <recording> <out-dir> <tag>
# Output: <out-dir>/<tag>-t0004.jpg is the frame at second 4 (frame N of a 1 fps pass is second N-1).
# Busy windows: a second 1 s after the previous frame whose scene-change score exceeds 0.3, from a second ffmpeg
# pass (select='gt(scene,0.3)' + showinfo on the same 1 fps, half-size stream). Chosen over a file-size heuristic
# because it does not depend on how detailed a screen is. Neighbouring seconds are joined into one window.
set -euo pipefail

if [ "$#" -ne 3 ]; then
  echo "usage: $0 <recording> <out-dir> <tag>" >&2
  exit 2
fi
rec=$1; out=$2; tag=$3
[ -f "$rec" ] || { echo "no such file: $rec" >&2; exit 1; }
command -v ffmpeg >/dev/null || { echo "ffmpeg not found (Linux: apt install ffmpeg, Mac: brew install ffmpeg)" >&2; exit 1; }
command -v ffprobe >/dev/null || { echo "ffprobe not found (comes with ffmpeg)" >&2; exit 1; }
mkdir -p "$out"

dur=$(ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 "$rec" | awk '{printf "%.1f", $1}')

tmp=$(mktemp -d "$out/.cut.XXXXXX")
trap 'rm -rf "$tmp"' EXIT

# Pass 1: frames. -q:v 4 is a good size/quality balance for reading text on a phone screen.
ffmpeg -v error -y -i "$rec" -vf "fps=1,scale=iw/2:-2" -q:v 4 "$tmp/%05d.jpg"

n=0
for f in "$tmp"/*.jpg; do
  [ -e "$f" ] || break
  n=$((n + 1))
  mv "$f" "$(printf '%s/%s-t%04d.jpg' "$out" "$tag" $((10#$(basename "$f" .jpg) - 1)))"
done

# Pass 2: busy windows.
ffmpeg -nostats -hide_banner -y -i "$rec" -vf "fps=1,scale=iw/2:-2,select='gt(scene,0.3)',showinfo" -f null - 2>&1 \
  | awk '/Parsed_showinfo/ { for (i = 1; i <= NF; i++) if ($i ~ /^pts_time:/) { split($i, a, ":"); printf "%d\n", a[2] + 0.5 } }' \
  | awk '$1 > 0' > "$tmp/busy.txt" || true

echo "recording: $rec"
echo "duration: ${dur} s"
echo "frames: $n in $out (names ${tag}-t0000.jpg to $(printf '%s-t%04d.jpg' "$tag" $((n - 1))))"
if [ -s "$tmp/busy.txt" ]; then
  printf 'busy windows (seconds with a big screen change): '
  awk 'NR == 1 { s = $1; p = $1; next }
       $1 <= p + 1 { p = $1; next }
       { printf "%s%s; ", (s == p ? "t" s : "t" s "-t" p), ""; s = $1; p = $1 }
       END { printf "%s\n", (s == p ? "t" s : "t" s "-t" p) }' "$tmp/busy.txt"
else
  echo "busy windows: none above the 0.3 threshold"
fi
