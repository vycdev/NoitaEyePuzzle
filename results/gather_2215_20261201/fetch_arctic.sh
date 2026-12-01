#!/bin/sh
# Polite sequential enumeration of r/noita post titles 2021-01-01..2024-12-31
# through the public Arctic Shift API. One request every ~22 s, saved as JSON.
set -u
cd "$(dirname "$0")/../../generated/gather_2215" || exit 1
UA="noita-eye-research/1.0"
API="https://arctic-shift.photon-reddit.com/api/posts/search"
windows="2021-01-01:2021-07-01 2021-07-01:2022-01-01 2022-01-01:2022-07-01 2022-07-01:2023-01-01 2023-01-01:2023-07-01 2023-07-01:2024-01-01 2024-01-01:2024-07-01 2024-07-01:2025-01-01"
terms="eye eyes glyph rune cipher decode"
for w in $windows; do
  a=${w%%:*}; b=${w##*:}
  for t in $terms; do
    out="posts_${a}_${t}.json"
    [ -s "$out" ] && continue
    curl -sS -A "$UA" --max-time 180 "$API?subreddit=noita&title=${t}&after=${a}&before=${b}&limit=100&sort=asc" -o "$out" 2>/dev/null
    if ! grep -q '"data":\[' "$out" 2>/dev/null; then
      sleep 25
      curl -sS -A "$UA" --max-time 180 "$API?subreddit=noita&title=${t}&after=${a}&before=${b}&limit=100&sort=asc" -o "$out" 2>/dev/null
    fi
    printf '%s %s %s\n' "$(date -u +%H:%M:%S)" "$a" "$t" >> fetch_log.txt
    sleep 22
  done
done
echo DONE >> fetch_log.txt
