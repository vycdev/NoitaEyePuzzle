"""Independent CSV, permutation, rank and occurrence-order audit."""
import csv
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, chain
import json
from pathlib import Path
from random import Random
import time

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'results/work/W473'
NAMES = 'E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()


def read():
    data = defaultdict(list)
    with (ROOT/'data/derived/trigrams.csv').open() as f:
        for record in csv.DictReader(f):
            label = record['message']
            panel = label[0].upper()+label[-1]
            assert len(data[panel])==int(record['index'])
            data[panel].append(int(record['digits_base5'],5))
    return [data[p][1:] for p in NAMES]


def order_conflicts(rows,a):
    # Two equal-length common prefixes order every shared pair of
    # numbered occurrences alike, irrespective of how either text ends.
    alphabet = sorted(set(chain.from_iterable(rows))-{a})
    conflicts = {}
    for b in alphabet:
        orders = defaultdict(dict)
        for j,r in enumerate(rows):
            aa = [k for k,x in enumerate(r) if x==a]
            bb = [k for k,x in enumerate(r) if x==b]
            # None denotes an unobserved occurrence, hence later than
            # any observed one. Only the first missing index is needed
            # at the first divergence.
            for u,ia in enumerate(aa+[None],1):
                for v,ib in enumerate(bb+[None],1):
                    if ia is None and ib is None:
                        continue
                    orders[u,v][j] = (ia,ib)
        for (u,v),seen in orders.items():
            for i,j in combinations(seen,2):
                x,y = seen[i]
                s,t = seen[j]
                if (y is None or (x is not None and x<y))!=(t is None or (s is not None and s<t)):
                    conflicts.setdefault((i,j),{}).setdefault(b,[u,v,x,y,s,t])

    def covered(group):
        return {b:cert for pair in combinations(group,2) for b,cert in conflicts.get(pair,{}).items()}

    def minimal():
        for n in range(2,len(rows)+1):
            good = [g for g in combinations(range(len(rows)),n) if len(covered(g))==len(alphabet)]
            if good:
                return good
        return []
    good = minimal()
    result = dict(unresolved=sorted(set(alphabet)-set(covered(range(9)))),
                  deletions=[NAMES[j] for j in range(9) if len(covered(sorted(set(range(9))-{j})))==82])
    if good:
        witness = {}
        for pair in combinations(good[0],2):
            for b,cert in conflicts.get(pair,{}).items():
                witness.setdefault(b,[NAMES[pair[0]],NAMES[pair[1]],*cert])
        result.update(panels=[NAMES[j] for j in good[0]],ties=len(good),proof=witness)
    return result


def null(rows,i):
    g = Random(int(sha256(('W473|N|%d'%i).encode()).hexdigest(),16))
    packet = []
    for r in rows:
        rest = r[2:]
        while True:
            g.shuffle(rest)
            if rest[0]!=5 and all(rest[k]!=rest[k-1] for k in range(1,len(rest))):
                packet.append([66,5]+rest)
                break
    return packet


def depths(rows):
    order = sorted(range(9),key=rows.__getitem__)
    k = [0]*9
    for i,j in zip(order,order[1:]):
        d = 0
        while rows[i][d]==rows[j][d]:
            d += 1
        k[i] = max(k[i],d)
        k[j] = max(k[j],d)
    return k


def recompute(rows,alphabet):
    # The per-panel inventory condition suffices for all N.
    for a in (66,5):
        assert not any(all(r.count(a)-r.count(b) in (0,1) for r in rows) for b in alphabet if a!=b)
    pooled = Counter(chain.from_iterable(rows))
    near = []
    far = []
    for r,k in zip(rows,depths(rows)):
        near.append(r.count(r[k]))
        far.append(pooled[r[k]])
    return [0,0,0,near.count(1),far.count(1),-sum(near),-sum(far)]


def ranks(samples):
    n = len(samples)
    scores = [Fraction(0)]*n
    for col in zip(*samples):
        t = sum(col)
        d = sum((x*n-t)**2 for x in col)//n
        for i,x in enumerate(col):
            delta = x*n-t
            if d:
                scores[i] = max(scores[i],Fraction(delta*abs(delta),d))
    return sum(x>=scores[0] for x in scores)


def main():
    start = time.perf_counter()
    rows = read()
    alphabet = set(chain.from_iterable(rows))
    observed = json.loads((OUT/'primary.json').read_text())
    target = json.loads((OUT/'scores.json').read_text())
    proof = {a:order_conflicts(rows,a) for a in (66,5)}
    print([{k:v for k,v in x.items() if k!='proof'} for x in proof.values()],flush=True)
    handoff = json.loads((OUT/'handoff.json').read_text())
    for a in (66,5):
        assert not proof[a]['unresolved'] and not handoff['arbitrary'][str(a)]
    for p,r,k in zip(NAMES,rows,depths(rows)):
        info = observed['description'][p]
        assert int(max(info['flanks'],key=int))==k
        for a,b in zip((66,5),handoff['eye'][0][0]):
            assert b in r[2:k] and a not in r[2:r.index(b)]
            assert sorted(chain.from_iterable(info['hits'][str(a)]))==[i for i,x in enumerate(r) if x==a]
    samples = [recompute(rows,alphabet)]+[recompute(null(rows,i),alphabet) for i in range(999)]
    assert samples==target
    tail = ranks(samples)
    assert tail==observed['family']['tail']
    out = dict(order=proof,tail=tail,seconds=time.perf_counter()-start)
    print(tail,out['seconds'])
    (OUT/'audit.json').write_text(json.dumps(out,indent=1)+'\n')


if __name__ == '__main__':
    main()
