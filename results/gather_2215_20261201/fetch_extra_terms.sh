#!/bin/sh
# Extra title terms that the main enumeration did not cover: trigram(s), cauldron,
# silmä, cipher-adjacent words used by the community.
set -u
cd "$(dirname "$0")/../../generated/gather_2215" || exit 1
UA="noita-eye-research/1.0"
API="https://arctic-shift.photon-reddit.com/api/posts/search"
for t in trigram trigrams cauldron; do
  for w in 2021-01-01:2021-07-01 2021-07-01:2022-01-01 2022-01-01:2022-07-01 2022-07-01:2023-01-01 2023-01-01:2023-07-01 2023-07-01:2024-01-01 2024-01-01:2024-07-01 2024-07-01:2025-01-01; do
    a=${w%%:*}; b=${w##*:}
    f="extra_${t}_${a}.json"
    [ -s "$f" ] && continue
    curl -sS -A "$UA" --max-time 180 "$API?subreddit=noita&title=${t}&after=${a}&before=${b}&limit=100&sort=asc" -o "$f" 2>/dev/null
    printf '%s extra %s %s\n' "$(date -u +%H:%M:%S)" "$t" "$a" >> fetch_log.txt
    sleep 60
  done
done
echo EXTRADONE >> fetch_log.txt
