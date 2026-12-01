#!/bin/sh
# Fill in the Something Awful 2021-2024 span at two-page steps.
set -u
cd "$(dirname "$0")/../../generated/gather_2215" || exit 1
p=148
while [ $p -le 218 ]; do
  f="sa$p.html"
  if [ ! -s "$f" ]; then
    curl -sS -A "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)" --max-time 45 "https://forums.somethingawful.com/showthread.php?threadid=3899511&pagenumber=$p" -o "$f"
    sleep 3
  fi
  p=$((p+2))
done
echo DONE
