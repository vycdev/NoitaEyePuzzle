"""Replay the deal with pre-2014-09-15 poro arithmetic (global LGM, no warm-up, rounded Random) and with
poro's 2017+ VectorShuffle (local CLGMRandom with one warm-up Next, floor Random, loop down to i=0).
Also list backward states that look like Unix timestamps inside the pre-2014 poro rounding era (descriptive only)."""
import sys, os, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from w686lib import S0, C0, H_AFTER, P, check_D

class LGM:                       # poro Global_LGMRandom / CLGMRandom, Schrage step in C long arithmetic
    def __init__(self, seed, warm=False):
        self.seed = float(seed)
        if warm: self.next()
    def next(self):
        i = int(self.seed); hi = i // 127773; lo = i - hi * 127773
        i = 16807 * lo - 2836 * hi
        if i <= 0: i += 2147483647
        self.seed = float(i); return self.seed * 4.656612875e-10
    def random_round(self, low, high):   # 2012-03-21 .. 2014-09-15
        return low + int(float(high - low) * self.next() + 0.5)
    def random_floor(self, low, high):   # 2014-09-15 onward
        return low + int(float(high - low + 1) * self.next())

D = check_D()
# (1) pre-2014: SetRandomSeeds(234899046); for i=82..1 swap(deck[i], deck[Random(0,i)])
g = LGM(S0); deck = list(range(83))
for i in range(82, 0, -1):
    j = g.random_round(0, i); deck[i], deck[j] = deck[j], deck[i]
print('pre-2014 global rounded loop i=82..1: deck == D', deck == D, 'tail', deck[74:], 'state after', int(g.seed), '(H=%d)' % H_AFTER)
g2 = LGM(S0); deck2 = list(range(83))
for i in range(82, -1, -1):
    j = g2.random_round(0, i); deck2[i], deck2[j] = deck2[j], deck2[i]
print('same loop down to i=0 (VectorShuffle-style bounds): deck == D', deck2 == D, 'state after', int(g2.seed))
# (2) 2017+ VectorShuffle(array, seed): CLGMRandom(seed) warms up once, floor Random, i = n-1..0
def vector_shuffle(seed):
    r = LGM(seed, warm=True); a = list(range(83))
    for i in range(82, -1, -1):
        j = r.random_floor(0, i); a[i], a[j] = a[j], a[i]
    return a
inv = pow(16807, P - 2, P)
seed_for_S = S0 * inv % P       # seed whose warm-up state is S0
v = vector_shuffle(seed_for_S)
print('VectorShuffle from the seed whose warmed state is S0: tail', v[74:], 'matches', sum(a == b for a, b in zip(v[74:], C0)), 'of 9')
# (3) backward states as Unix timestamps in [2006-03-14 (poro random.h created), 2014-09-15 (rounding removed)]
lo = int(datetime.datetime(2006, 3, 14, tzinfo=datetime.timezone.utc).timestamp())
hi = int(datetime.datetime(2014, 9, 15, tzinfo=datetime.timezone.utc).timestamp())
frac = (hi - lo) / (P - 1)
s = S0; hits = []
for k in range(0, 1001):
    if lo <= s <= hi:
        hits.append((k, s, datetime.datetime.fromtimestamp(s, datetime.timezone.utc).isoformat()))
    s = s * inv % P
print('state as time(NULL): k=0 is', datetime.datetime.fromtimestamp(S0, datetime.timezone.utc).isoformat())
print('backward k=0..1000 in the window: %d (expected by chance %.1f, %.3f per step); first five:' % (len(hits), 1001 * frac, frac), hits[:5])

import json, hashlib
src = {f: hashlib.sha256(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'poro', f), 'rb').read()).hexdigest()
       for f in ['2012_random.h', '2012_random.cpp', 'random.h', 'random.cpp']}
json.dump(dict(
    sources=dict(repo='gummikana/poro', files_sha256=src,
                 commits={'b18bd50 2012-03-21': 'SetRandomSeeds(int); global LGM SetSeed direct; Random(lo,hi)=lo+(int)((hi-lo)*Next()+0.5)',
                          'fd625d3 2014-09-15': 'Random changed to lo+(int)((hi-lo+1)*Next()) (floor)',
                          'd6b5388 2016-02-10': 'CLGMRandom::SetSeed calls Next() once (warm-up); global unchanged',
                          '1036cad 2017-12-01': 'VectorShuffle(vector, seed): local CLGMRandom(seed), for i=n-1..0 j=Random(0,i), swap',
                          '873a488 2019-10-04': 'SetSeed halves seeds >= 2147483647'}),
    pre2014_global_rounded_loop_82_to_1=dict(deck_equals_D=deck == D, tail=deck[74:], state_after=int(g.seed)),
    pre2014_loop_82_to_0=dict(deck_equals_D=deck2 == D, state_after=int(g2.seed)),
    vectorshuffle_2017=dict(seed_used=seed_for_S, tail=v[74:], matches_of_9=sum(a == b for a, b in zip(v[74:], C0))),
    time_seed=dict(k0_date=datetime.datetime.fromtimestamp(S0, datetime.timezone.utc).isoformat(), window=[lo, hi],
                   hits_k0_1000=len(hits), expected=round(1001 * frac, 1), first=hits[:5])),
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'publish', 'poro.json'), 'w'), indent=1)
print('wrote publish/poro.json')
