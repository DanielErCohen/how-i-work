#!/usr/bin/env bash
# Cut a screen recording into half-size JPEGs and list the busy windows.
# Usage: cut-frames.sh <recording> <out-dir> <tag> [frames-per-second]
# Frames per second is a whole number from 1 to 9, default 1 (one digit keeps the names in time order).
# Output at 1 fps: <out-dir>/<tag>-t0004.jpg is the frame at second 4.
# Output at 2 or more fps: <out-dir>/<tag>-t0004-1.jpg is the second frame inside second 4 (4.5 s at 2 fps), and
#   <tag>-t0004-0.jpg is the frame at 4.0 s. Names sort in time order in both cases.
# The tag's earlier frames in <out-dir> are deleted first, so one folder never mixes two cuts. To cut a recording again
# at a higher rate, give it another out-dir or another tag.
# Busy windows: a second whose scene-change score from the previous frame exceeds 0.3, from a second ffmpeg pass
# (select='gt(scene,0.3)' + showinfo on the same half-size stream). Chosen over a file-size heuristic
# because it does not depend on how detailed a screen is. Neighbouring seconds are joined into one window.
set -euo pipefail

if [ "$#" -lt 3 ] || [ "$#" -gt 4 ]; then
  echo "usage: $0 <recording> <out-dir> <tag> [frames-per-second]" >&2
  exit 2
fi
rec=$1; out=$2; tag=$3; fps=${4:-1}
[ -f "$rec" ] || { echo "no such file: $rec" >&2; exit 1; }
case "$tag" in ''|*[!A-Za-z0-9_-]*) echo "the tag may hold only letters, digits, - and _: $tag" >&2; exit 2;; esac
case "$fps" in ''|*[!0-9]*|0*) echo "frames per second must be a whole number from 1 to 9: $fps" >&2; exit 2;; esac
[ "$fps" -le 9 ] || { echo "frames per second must be a whole number from 1 to 9: $fps" >&2; exit 2; }
command -v ffmpeg >/dev/null || { echo "ffmpeg not found (Linux: apt install ffmpeg, Mac: brew install ffmpeg)" >&2; exit 1; }
command -v ffprobe >/dev/null || { echo "ffprobe not found (comes with ffmpeg)" >&2; exit 1; }

dur=$(ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 "$rec" 2>/dev/null | awk 'NR == 1 && $1 + 0 > 0 { printf "%.1f", $1 }') || true
[ -n "$dur" ] || { echo "not a readable video: $rec" >&2; exit 1; }

# The input is valid: only now touch the out folder.
mkdir -p "$out"
rm -f "$out/$tag"-t[0-9][0-9][0-9][0-9].jpg "$out/$tag"-t[0-9][0-9][0-9][0-9]-[0-9]*.jpg

tmp=$(mktemp -d "$out/.cut.XXXXXX")
trap 'rm -rf "$tmp"' EXIT

# Pass 1: frames. -q:v 4 is a good size/quality balance for reading text on a phone screen.
ffmpeg -v error -y -i "$rec" -vf "fps=$fps,scale=iw/2:-2" -q:v 4 "$tmp/%06d.jpg"

n=0
for f in "$tmp"/*.jpg; do
  [ -e "$f" ] || break
  i=$((10#$(basename "$f" .jpg) - 1))
  n=$((n + 1))
  if [ "$fps" -eq 1 ]; then
    name=$(printf '%s-t%04d.jpg' "$tag" "$i")
  else
    name=$(printf '%s-t%04d-%d.jpg' "$tag" $((i / fps)) $((i % fps)))
  fi
  mv "$f" "$out/$name"
done
[ "$n" -gt 0 ] || { echo "no frames could be cut from $rec" >&2; exit 1; }

# Pass 2: busy windows.
ffmpeg -nostats -hide_banner -y -i "$rec" -vf "fps=$fps,scale=iw/2:-2,select='gt(scene,0.3)',showinfo" -f null - 2>&1 \
  | awk -v fps="$fps" '/Parsed_showinfo/ { for (i = 1; i <= NF; i++) if ($i ~ /^pts_time:/) { split($i, a, ":"); printf "%d\n", (fps == 1 ? a[2] + 0.5 : a[2]) } }' \
  | awk '$1 > 0' | sort -nu > "$tmp/busy.txt" || true

last=$((n - 1))
if [ "$fps" -eq 1 ]; then first_name=$(printf '%s-t0000.jpg' "$tag"); last_name=$(printf '%s-t%04d.jpg' "$tag" "$last")
else first_name=$(printf '%s-t0000-0.jpg' "$tag"); last_name=$(printf '%s-t%04d-%d.jpg' "$tag" $((last / fps)) $((last % fps))); fi
echo "recording: $rec"
echo "duration: ${dur} s"
echo "frames: $n at $fps per second in $out (names $first_name to $last_name)"
if [ -s "$tmp/busy.txt" ]; then
  printf 'busy windows (seconds with a big screen change): '
  awk 'NR == 1 { s = $1; p = $1; next }
       $1 <= p + 1 { p = $1; next }
       { printf "%s%s; ", (s == p ? "t" s : "t" s "-t" p), ""; s = $1; p = $1 }
       END { printf "%s\n", (s == p ? "t" s : "t" s "-t" p) }' "$tmp/busy.txt"
else
  echo "busy windows: none above the 0.3 threshold"
fi
