"""W473. Run from repository root with python3 -B."""
import hashlib
import itertools as it
import json
import random
import statistics
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts/work/W452'))
import screen

OUT = ROOT / 'results/work/W473'
HEAD = (66, 5)
P = screen.PANELS
KEYS = ('66', '5', 'joint', 'local_single', 'global_single', 'local_neg', 'global_neg')


def rng(arm, i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W473|{arm}|{i}'.encode()).digest(), 'big'))


def inputs():
    rows, pos = screen.verified_bodies()
    _, masks = screen.atlas_mask(rows)
    assert all(r[:2] == HEAD for r in rows)
    assert sum(map(len, rows)) == 1027 and sum(map(len, masks)) == 363
    return rows, masks, [pos[p][0]['value'] for p in P]


def shuffled(rows, randomizer, fixed=None):
    out = []
    for j, r in enumerate(rows):
        free = [i for i in range(len(r)) if i not in (fixed[j] if fixed else (0, 1))]
        values = [r[i] for i in free]
        q = list(r)
        while True:
            randomizer.shuffle(values)
            for i, x in zip(free, values):
                q[i] = x
            if all(x != y for x, y in zip(q, q[1:])):
                break
        assert sorted(q) == sorted(r) and q[:2] == list(HEAD)
        out.append(tuple(q))
    return tuple(out)


def heads(rows):
    depths = [set() for _ in rows]
    for i, j in it.combinations(range(len(rows)), 2):
        k = next(k for k, (x, y) in enumerate(zip(rows[i], rows[j])) if x != y)
        depths[i].add(k)
        depths[j].add(k)
    # Independent trie walk, one level at a time
    for j, r in enumerate(rows):
        group = list(rows)
        splits = []
        for i, x in enumerate(r):
            new = [t for t in group if t[i] == x]
            if len(new) < len(group):
                splits.append(i)
            group = new
            if len(group) == 1:
                break
        assert splits == sorted(depths[j])
    return [sorted(d) for d in depths]


def flanks(rows, lengths):
    pooled = Counter(it.chain.from_iterable(rows))
    local = [r.count(r[k]) for r, k in zip(rows, lengths)]
    glob = [pooled[r[k]] for r, k in zip(rows, lengths)]
    return [local.count(1), glob.count(1), -sum(local), -sum(glob)]


def first_fail(rows, a, b):
    for j, r in enumerate(rows):
        want = a
        for i, x in enumerate(r):
            if x == a or x == b:
                if x != want:
                    return [P[j], i, want, x]
                want = b if x == a else a
    return None


def replay(places, a, b):
    for j, loc in enumerate(places):
        diff = 0
        for i in sorted(loc[a] + loc[b]):
            diff += 1 if i in loc[a] else -1
            if diff not in (0, 1):
                return [P[j], i, a if diff < 0 else b, b if diff < 0 else a]
    return None


def search(rows, alphabet):
    locs = [{a: [] for a in alphabet} for _ in rows]
    for loc, r in zip(locs, rows):
        for i, x in enumerate(r):
            loc[x].append(i)
    good, receipts = [], {}
    for a in HEAD:
        good.append([])
        receipts[a] = {}
        for b in alphabet:
            if a == b:
                continue
            fail = first_fail(rows, a, b)
            assert fail == replay(locs, a, b)
            support = sum(bool(t[b]) for t in locs)
            receipts[a][b] = (support, fail)
            if fail is None and support >= 3:
                good[-1].append(b)
    pairs = [(x, y) for x, y in it.product(*good) if len({*HEAD, x, y}) == 4]
    assert len(pairs) == sum(y not in HEAD and y != x for x in good[0] if x not in HEAD for y in good[1])
    return [len(good[0]), len(good[1]), len(pairs)], pairs, receipts


def family(samples):
    cols = list(zip(*samples))
    means = list(map(statistics.mean, cols))
    sd = list(map(statistics.pstdev, cols))
    zs = [[(x-m)/s if s else 0 for x, m, s in zip(row, means, sd)] for row in samples]
    mx = list(map(max, zs))
    return dict(n=len(samples), maximum=mx[0], tail=sum(z >= mx[0] for z in mx),
                columns={k: dict(eye=c[0], null=dict(sorted(Counter(c[1:]).items())),
                                 mean=m, sd=s, z=z, adjusted=sum(t >= z for t in mx),
                                 upper=sum(v >= c[0] for v in c))
                         for k, c, m, s, z in zip(KEYS, cols, means, sd, zs[0])})


def describe(rows, masks, frames):
    pooled = Counter(it.chain.from_iterable(rows))
    desc = {}
    for p, r, mask, frame, ds in zip(P, rows, masks, frames, heads(rows)):
        groups = [range(2), range(2, 24), sorted(mask - set(range(24))), sorted(set(range(24, len(r))) - mask)]
        assert sorted(it.chain.from_iterable(groups)) == list(range(len(r)))
        desc[p] = dict(n=list(map(len, groups)), frame=frame, frame_body_freq=[r.count(frame), pooled[frame]],
                       flanks={k: [r[k-1], r[k], r.count(r[k]), pooled[r[k]]] for k in ds},
                       hits={a: [[i for i in g if r[i] == a] for g in groups] for a in HEAD})
    return desc


def plant(rows, alphabet, i):
    g = rng('plants', i)
    partners = g.sample(sorted(set(alphabet)-set(HEAD)), 2)
    others = sorted(set(alphabet)-set(HEAD)-set(partners))
    packets = [[], [], []]
    for r in rows:
        sites = sorted(g.sample(range(3, len(r)-5), 6))
        sites = [s+k for k, s in enumerate(sites)]
        g.shuffle(sites)
        base = []
        while len(base) < len(r):
            x = g.choice(others)
            if not base or x != base[-1]:
                base.append(x)
        arms = [list(base) for _ in packets]
        for j, (a, b) in enumerate(zip(HEAD, partners)):
            alt = [b, a, b]
            biased = [a if g.random() < .9 else b for _ in alt]
            balanced = g.sample(alt, 3)
            for q, draws in zip(arms, (alt, biased, balanced)):
                q[j] = a
                for s, x in zip(sorted(sites[3*j:3*j+3]), draws):
                    q[s] = x
        for packet, q in zip(packets, arms):
            assert all(x != y for x, y in zip(q, q[1:]))
            packet.append(tuple(q))
    return tuple(partners), packets


def checks():
    for n in range(1, 11):
        for seq in it.product((0, 1), repeat=n):
            d = {x: [i for i, y in enumerate(seq) if y == x] for x in (0, 1)}
            assert first_fail([seq], 0, 1) == replay([d], 0, 1)
    tiny = [(66, 5, 1, 2), (66, 5, 1, 3), (66, 5, 4, 1)]
    assert heads(tiny) == [[2, 3], [2, 3], [2]]
    assert flanks(tiny, [3, 3, 2]) == [3, 3, -3, -3]
    for a in HEAD:
        for x in [1, a]:
            q = [(66, 5, 8, x)+tuple(range(10, 32))]
            # Use two rows with different third cells for a literal two-cell head.
            q.append((66, 5, 9, 1)+tuple(range(10, 32)))
            assert describe(q, [set(), set()], [0, 1])['E1']['hits'][a][1] == ([3] if x == a else [])


def main():
    start = time.perf_counter()
    checks()
    rows, masks, frames = inputs()
    alphabet = sorted(set(it.chain.from_iterable(rows)))
    assert len(alphabet) == 83
    desc = describe(rows, masks, frames)
    scores, pairs, receipts = search(rows, alphabet)
    samples = [scores + flanks(rows, list(map(max, heads(rows))))]
    null_heads = Counter()
    for i in range(999):
        q = shuffled(rows, rng('N', i))
        depths = list(map(max, heads(q)))
        null_heads.update(depths)
        samples.append(search(q, alphabet)[0] + flanks(q, depths))
    controls = []
    for i in range(256):
        target, arms = plant(rows, alphabet, i)
        controls.append([])
        for q in arms:
            counts, found, _ = search(q, alphabet)
            controls[-1].append([int(target in found), int(bool(found)), *counts])
    totals = [[sum(col) for col in zip(*arm)] for arm in zip(*controls)]
    result = dict(description=desc, partners=receipts, pairs=pairs, family=family(samples),
                  null_heads=null_heads, controls=totals, seconds=time.perf_counter()-start)
    (OUT/'primary.json').write_text(json.dumps(result, indent=1)+'\n')
    (OUT/'scores.json').write_text(json.dumps(samples)+'\n')
    print(desc, totals, result['seconds'])
    for k, v in result['family']['columns'].items():
        print(k, {a: b for a, b in v.items() if a != 'null'})
    print(null_heads, result['family']['tail'])


if __name__ == '__main__':
    main()
