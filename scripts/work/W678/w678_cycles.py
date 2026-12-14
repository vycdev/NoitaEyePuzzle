"""Exploratory (not pre-registered): cycle structure of D and the cycle distance between adjacent body symbols."""
import json
import numpy as np
from decks import deck_from, SEED, P
from w678_links import load, events, null_maps

msgs = load('messages.json')
dr, _ = deck_from(SEED, 'round'); dt, _ = deck_from(SEED, 'trunc')
eight = [i for i in range(9) if i != 3]
ev = events(msgs, 1, eight, drop_prefixes_of=3)
A, B = ev[1]

def cycles(perm):
    seen = [False] * 83; cyc = []
    for s in range(83):
        if not seen[s]:
            c = []; x = s
            while not seen[x]:
                seen[x] = True; c.append(x); x = perm[x]
            cyc.append(c)
    return cyc

def dist_hist(perm, A, B, maxd=12):
    # forward distance e >= 1 with perm^e[b] = a ; 0 = different cycle
    cid = {}; pos = {}; L = {}
    for i, c in enumerate(cycles(perm)):
        for j, x in enumerate(c):
            cid[x] = i; pos[x] = j; L[x] = len(c)
    h = np.zeros(maxd + 2, int)  # [different, 1..maxd, >maxd]
    for a, b in zip(A, B):
        if cid[a] != cid[b]:
            h[0] += 1
        else:
            e = (pos[a] - pos[b]) % L[b]
            h[min(e, maxd + 1)] += 1
    return h

out = {}
for name, D in (('Dr', dr), ('Dt', dt)):
    cyc = cycles(D)
    out[name] = {'cycle_lengths': sorted([len(c) for c in cyc], reverse=True), 'obs_hist': dist_hist(D, A, B).tolist()}
rng = np.random.default_rng(6784)
nh = []
for _ in range(1000):
    s = int(rng.integers(1, P))
    nh.append(dist_hist(deck_from(s, 'round')[0], A, B))
nh = np.array(nh)
out['N2_mean_hist'] = nh.mean(0).round(2).tolist()
o = np.array(out['Dr']['obs_hist'])
out['Dr_p_lower_per_bin'] = [float((1 + (nh[:, i] <= o[i]).sum()) / 1001) for i in range(len(o))]
# backward short distance (e = -1..-3 i.e. cycle length minus 1..3) handled by the >maxd bin; report short-both-ways
print(json.dumps(out, indent=None))
json.dump(out, open('cycles.json', 'w'), indent=1)
