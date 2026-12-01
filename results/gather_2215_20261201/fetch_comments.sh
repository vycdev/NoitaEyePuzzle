#!/bin/sh
# Fetch comment trees for named r/noita posts through the public Arctic Shift API.
set -u
cd "$(dirname "$0")/../../generated/gather_2215" || exit 1
UA="noita-eye-research/1.0"
for id in "$@"; do
  [ -s "c_${id}.json" ] && continue
  curl -sS -A "$UA" --max-time 150 "https://arctic-shift.photon-reddit.com/api/comments/search?link_id=${id}&limit=100&sort=asc" -o "c_${id}.json" 2>/dev/null
  sleep 16
done
exit 0
