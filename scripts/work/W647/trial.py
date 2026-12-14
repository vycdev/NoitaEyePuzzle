"""W647 primary and independent path replay. Run with python3 -B from root."""
import hashlib
import json
import random
import sys
import time
from collections import Counter
from itertools import product
from pathlib import Path

sys.path.insert(0, 'scripts/work/W576')
import screen576 as w
old = w.old
sys.path.insert(0, str(Path(__file__).resolve().parent))
OUT = Path('results/work/W647')


def rng(arm, i):
    return random.Random(int.from_bytes(hashlib.sha256(
        f'W647|{arm}|{i}'.encode()).digest(), 'big'))


def save(name, obj):
    data = json.dumps(obj, separators=(',', ':')) + '\n'
    assert len(data) < 2**20
    (OUT / (name + '.json')).write_text(data)


def erase(s):
    stack = []
    at = {}
    for x in s:
        if x in at:
            while stack[-1] != x:
                del at[stack.pop()]
        else:
            at[x] = len(stack)
            stack.append(x)
    return stack


def departures(s):
    last = {}
    for j in reversed(range(len(s)-1)):
        last.setdefault(s[j], j)
    path = [s[0]]
    i = -1
    while path[-1] != s[-1]:
        j = last[path[-1]]
        assert j > i
        i = j
        path.append(s[j+1])
    return path


def score(s):
    a = erase(s)
    assert a == departures(s)
    return len(a)


def tiny():
    counts = w.exact_check()
    n = 0
    for k in range(1,10):
        for s in product(range(3), repeat=k):
            assert 1 <= score(s) <= len(set(s))
            n += 1
    counts['all_path_checks'] = n
    return counts


def inputs():
    x, mask, runs = old.load()
    obs = [tuple(x[p][a:b]) for p,a,b in runs]
    sampler = old.n_sampler(x, runs)
    def draw(g):
        packet = sampler(g)
        y = [m[:] for m in x]
        for (p,a,b),s in zip(runs, packet):
            y[p][a:b] = s
        assert old.legal(y)
        for p,m in enumerate(y):
            assert sorted(m) == sorted(x[p])
            assert all(m[i] == x[p][i] for i in mask[p])
        return packet
    return obs, draw, runs


def euler(gen, g):
    s = gen.draw(g)
    assert (s[0],s[-1]) == (gen.start,gen.root)
    # Independent radix encoding of all edges, including any parallel arcs.
    assert sorted(83*a+b for a,b in zip(s,s[1:])) == sorted(
        83*gen.seq[i-1]+gen.seq[i] for i in range(1,len(gen.seq)))
    return tuple(s)


def pick(base, g):
    packet, choices = [], []
    for span in base:
        gen = old.EulerSampler(span)
        pool = [euler(gen,g) for _ in range(64)]
        lengths = list(map(score,pool))
        ties = [j for j,t in enumerate(lengths) if t == min(lengths)]
        j = g.choice(ties)
        packet.append(pool[j])
        choices.append([j,len(ties),min(lengths),max(lengths)])
    return packet, choices


def call(m,d):
    return min(m,d) <= .025 and max(m,d) <= .05


def test(packet, draw, arm, i, B):
    lengths = list(map(score,packet))
    T = sum(lengths)
    gens = list(map(old.EulerSampler,packet))
    out = dict(T=T,lengths=lengths,paths=list(map(erase,packet)))
    for law in 'MD':
        g = rng(arm+law,i)
        hist = Counter()
        distinct = [set() for _ in packet]
        individual = [Counter() for _ in packet]
        for _ in range(B):
            z = draw(g) if law == 'M' else [euler(gen,g) for gen in gens]
            t = list(map(score,z))
            hist[sum(t)] += 1
            for j,s in enumerate(z):
                distinct[j].add(s)
                individual[j][t[j]] += 1
        le = sum(m for k,m in hist.items() if k<=T)
        out[law] = dict(le=le,ties=hist[T],p=(1+le)/(1+B),hist=sorted(hist.items()),
                        seen=list(map(len,distinct)),local=[sorted(h.items()) for h in individual])
    out['call'] = call(out['M']['p'],out['D']['p'])
    return out


if __name__ == '__main__':
    start = time.monotonic()
    checks = tiny()
    obs, draw, runs = inputs()
    print(checks,runs,flush=True)
    data = dict(checks=checks,runs=runs)
    for arm in ('pos','neg'):
        rows = []
        for i in range(24):
            if arm == 'pos':
                packet, choices = pick(draw(rng('base',i)),rng('pick',i))
            else:
                packet, choices = draw(rng('neg',i)),[]
            row = test(packet,draw,arm,i,199)
            row.update(choices=choices)
            rows.append(row)
        data[arm] = rows
        print(arm,sum(r['call'] for r in rows),time.monotonic()-start,flush=True)
    data['seconds'] = time.monotonic()-start
    save('controls',data)
    eye = test(obs,draw,'eye',0,999)
    eye['seconds'] = time.monotonic()-start-data['seconds']
    save('eye',eye)
    print(eye['T'],eye['lengths'],eye['M']['p'],eye['D']['p'],eye['seconds'])
