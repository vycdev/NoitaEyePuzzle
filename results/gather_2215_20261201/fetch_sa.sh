#!/bin/sh
# Sample Something Awful Noita thread pages 2021-2024 for eye/glyph mentions.
set -u
cd "$(dirname "$0")/../../generated/gather_2215" || exit 1
for p in 150 155 165 170 175 185 190 195 200 205 210 215; do
  f="sa$p.html"
  [ -s "$f" ] || curl -sS -A "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)" --max-time 45 "https://forums.somethingawful.com/showthread.php?threadid=3899511&pagenumber=$p" -o "$f"
  sleep 4
done
echo DONE
