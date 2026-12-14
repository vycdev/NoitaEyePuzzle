"""Build nine-state tuples for W674's coupled-world hits (all ten targets) and check placement/seeding."""
import json, csv, sys, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from w686lib import *

ms = masks()
info = json.load(open(os.path.join(HERE, 'MAP_AND_COMMUNITY.json')))
names = [a['archive'] for a in info['archives']]
print('archives', names)
# control 1: example locations
n_ok = 0
rows = list(csv.DictReader(open(os.path.join(HERE, 'EXAMPLE_LOCATIONS.csv'))))
builds = sorted(set(r['build'] for r in rows))
print('builds', builds, len(rows))
cache = {}
for r in rows:
    t = 0 if r['build'] == 'october' else 1
    key = (int(r['seed']), t)
    if key not in cache:
        cache[key] = placement(int(r['seed']), ms[t][1])
    assert cache[key][int(r['id'])] == (int(r['x']), int(r['y'])), r
    n_ok += 1
print('example rows matched', n_ok)

# hits
H = []
for n in ['coupled_pilot', 'coupled', 'part_0_96', 'part_96_128']:
    d = json.load(open(os.path.join(HERE, 'w674', n + '.json')))
    H += d['hits']
print('hits', len(H), collections.Counter(h[0] for h in H))
# targets
import random
rng = random.Random(67420261214)
TARGETS = [S0] + [rng.randrange(1, P) for _ in range(999)]
tuples = []   # dicts
seen = collections.Counter()
for tid, w, x, y, a, b, s, d in H:
    assert ref.seed_state(w, x, y) == s
    assert advance(s, d) == TARGETS[tid]
    for t, sid in ((0, a), (1, b)):
        if sid < 0:
            continue
        loc = placement(w, ms[t][1])
        assert loc[sid] == (x, y), (w, t, sid, loc.get(sid), x, y)
        assert len(loc) == 9
        sig = [advance(ref.seed_state(w, *loc[j]), d) for j in range(9)]
        assert sig[sid] == TARGETS[tid]
        key = tuple(sig)
        seen[(tid, key)] += 1
        if seen[(tid, key)] == 1:
            tuples.append(dict(target=tid, world=w, mask=t, slot=sid, d=d, xy=[x, y], locs=[loc[j] for j in range(9)], sig=sig))
print('tuples', len(tuples), 'by target', collections.Counter(t['target'] for t in tuples),
      'duplicate tuple copies', sum(v - 1 for v in seen.values()))
# anchor check
anc = [t for t in tuples if t['world'] == 44541219]
print('anchor', [(t['mask'], t['slot'], t['d'], t['xy'], t['sig'][t['slot']]) for t in anc])
# direct-path worlds (W674): world 234899046 direct, world 1055879349 placement stream, d=0
z = 1055879349 ^ 0xe4bc7e0
print('placement-stream world first state', ref.step(z if z < P else z // 2), 'target', S0)
direct = []
for w in (234899046, 1055879349):
    for t in (0, 1):
        loc = placement(w, ms[t][1])
        sig = [ref.seed_state(w, *loc[j]) for j in range(9)]
        direct.append(dict(target=0, world=w, mask=t, slot=-1, d=0, xy=None, locs=[loc[j] for j in range(9)], sig=sig, direct=True))
json.dump(dict(tuples=tuples, direct=direct, targets=TARGETS[:10]), open(os.path.join(HERE, 'tuples.json'), 'w'))
