#!/bin/sh
# W776 build. Patches only W700's eye constants into macros (seed, turn period,
# null flag), like W745N's patch.sh; no algorithmic line changes.
# Usage: W700=<path to scripts/work/W700> B=<build dir> sh build.sh [extra clang flags]
set -eu
W700=${W700:-scripts/work/W700}
S=$(dirname "$0")
B=${B:-generated/work_W776}
mkdir -p "$B"
sed -e 's|int64_t s=234899046, p=2147483647;|int64_t s=W776_SEED, p=2147483647;|' \
    -e 's|assert(s==278659395);|assert(W776_SEED!=234899046LL \|\| s==278659395);|' \
    -e 's|assert(a\[0\]==deck\[74+id\]);|assert(W776_NULL \|\| a[0]==deck[74+id]);|' "$W700/fast.hpp" > "$B/fast.hpp"
sed -e 's|constexpr int turns=4484,|constexpr int turns=W776_TURNS,|' "$W700/phase.hpp" > "$B/phase.hpp"
cp "$W700/history.cpp" "$B/history.cpp"
diff "$W700/fast.hpp" "$B/fast.hpp" | grep '^>' || true
diff "$W700/phase.hpp" "$B/phase.hpp" | grep '^>' || true
