#!/bin/bash
# Make a patched copy of the W700/W724/W745 sources. Only eye-specific
# constants become macros (seed, turn period, null flag) and intermediate
# paths become generated/run/. No algorithmic line changes.
set -euo pipefail
SRC=$1   # extracted repository subset
DST=$2   # patched tree
rm -rf "$DST"; mkdir -p "$DST/scripts/work"
cp -r "$SRC/scripts/work/W700" "$SRC/scripts/work/W724" "$SRC/scripts/work/W745" "$DST/scripts/work/"
cd "$DST/scripts/work"
sed -i -e 's|int64_t s=234899046, p=2147483647;|int64_t s=W745N_SEED, p=2147483647;|' \
       -e 's|assert(s==278659395);|assert(W745N_SEED!=234899046LL \|\| s==278659395);|' \
       -e 's|assert(a\[0\]==deck\[74+id\]);|assert(W745N_NULL \|\| a[0]==deck[74+id]);|' W700/fast.hpp
sed -i -e 's|constexpr int turns=4484,|constexpr int turns=W745N_TURNS,|' W700/phase.hpp
sed -i -e 's|constexpr int M=82, turns=4484, P=M\*turns;|constexpr int M=82, turns=W745N_TURNS, P=M*turns;|' \
       -e 's|long long s=234899046, p=2147483647;|long long s=W745N_SEED, p=2147483647;|' \
       -e 's|if(i==74) assert(s==1465118639);|if(i==74) assert(W745N_SEED!=234899046LL \|\| s==1465118639);|' \
       -e 's|assert(s==278659395);|assert(W745N_SEED!=234899046LL \|\| s==278659395);|' \
       -e 's|assert(cin \&\& v\[j\]\[0\]==m.deal\[74+j\] \&\& v\[j\]\[1\]==66 \&\& v\[j\]\[2\]==5);|assert(cin \&\& (W745N_NULL \|\| (v[j][0]==m.deal[74+j] \&\& v[j][1]==66 \&\& v[j][2]==5)));|' \
       -e 's|int n;f>>n;assert(f \&\& n==198);|int n;f>>n;assert(f \&\& (W745N_NULL \|\| n==198));|' W724/physical.hpp
sed -i -e 's|int n; f>>n; assert(f \&\& n==198);|int n; f>>n; assert(f \&\& (W745N_NULL \|\| n==198));|' \
       -e 's|assert(total==95382);|assert(W745N_NULL \|\| total==95382);|' W724/domain.hpp
sed -i -e 's|assert(total==95382);|assert(W745N_NULL \|\| total==95382);|' W724/paircheck.cpp
# compressedReduce (the 79-swap reduced tape) is never called with the full tape; its period check is eye-only.
sed -i -e 's|static_assert(k==60);|static_assert(W745N_NULL \|\| k==60);|' W724/domain.hpp
sed -i -e 's|assert(row\[0\]==m.deal\[74+j\]);|assert(W745N_NULL \|\| row[0]==m.deal[74+j]);|' W745/forward.hpp
# Native forward replay: frame glyphs are read from the panel (identical for the eyes, where they are D[74+j],66,5).
sed -i -e 's|if(f==3) assert(row\[1\]==66 \&\& row\[2\]==5);|if(f==3 \&\& !W745N_NULL) assert(row[1]==66 \&\& row[2]==5);|' \
       -e 's|Wire output={deck\[74+j\]};|Wire output(row.begin(),row.begin()+f);|' \
       -e 's|if(f==3){output.push_back(66);output.push_back(5);}|/* W745N: frame glyphs copied above */|' W745/forward.hpp
for f in W724/domain.hpp W724/physical.hpp W724/pair.cpp W724/paircheck.cpp W724/propagate.cpp W745/decide.cpp; do
  sed -i -e 's|generated/work_W724/|generated/run/|g' -e 's|generated/work_W745/|generated/run/|g' "$f"
done
# Report every changed line against the source for the receipt.
for f in W700/fast.hpp W700/phase.hpp W724/physical.hpp W724/domain.hpp W724/paircheck.cpp W745/forward.hpp W724/pair.cpp W724/propagate.cpp W745/decide.cpp; do
  diff "$SRC/scripts/work/$f" "$f" | grep '^>' | sed "s|^|$f |" || true
done
