#!/bin/sh
# Second polite pass over the Arctic Shift post-title windows that returned
# "Timeout" on the first pass. One request every 45 s, three tries per file.
set -u
cd "$(dirname "$0")/../../generated/gather_2215" || exit 1
UA="noita-eye-research/1.0"
API="https://arctic-shift.photon-reddit.com/api/posts/search"
sleep 300
for f in $(grep -l '"error"' posts_*.json 2>/dev/null); do
  base=${f#posts_}; base=${base%.json}
  a=$(echo "$base" | cut -d_ -f1)
  t=$(echo "$base" | cut -d_ -f2)
  case "$a" in
    2021-01-01) b=2021-07-01 ;;
    2021-07-01) b=2022-01-01 ;;
    2022-01-01) b=2022-07-01 ;;
    2022-07-01) b=2023-01-01 ;;
    2023-01-01) b=2023-07-01 ;;
    2023-07-01) b=2024-01-01 ;;
    2024-01-01) b=2024-07-01 ;;
    *) b=2025-01-01 ;;
  esac
  n=0
  while [ $n -lt 3 ]; do
    curl -sS -A "$UA" --max-time 180 "$API?subreddit=noita&title=${t}&after=${a}&before=${b}&limit=100&sort=asc" -o "posts_${a}_${t}.json" 2>/dev/null
    grep -q '"data":\[' "posts_${a}_${t}.json" && break
    n=$((n+1)); sleep 45
  done
  printf '%s retry %s %s out=%s\n' "$(date -u +%H:%M:%S)" "$a" "$t" "$n" >> fetch_log.txt
  sleep 45
done
echo RETRYDONE >> fetch_log.txt
