"""W499. Run from repository root with python3 -B."""
import csv
import hashlib
import itertools
import json
import math
from pathlib import Path
import random
import statistics
import sys
import time
from collections import Counter, defaultdict

sys.path.insert(0, 'scripts/work/W060')
import gate
import solver

OUT = Path('results/work/W499')
ATLAS = Path('results/eye_passage_context_atlas_20261029/ATLAS.json')
GEAR = [7,6,7,5,6,7,6,8,6,10,5,6,5,7,6,5,9]
PAIRS = list(itertools.combinations(range(17), 2))


def rng(arm, case):
    return random.Random(int(hashlib.sha256(f'W499|{arm}|{case}'.encode()).hexdigest(), 16))


def shape(x):
    labels = {}
    return bytes(labels.setdefault(v, len(labels)) for v in x)


def atlas():
    messages = json.loads(Path('data/derived/messages.json').read_text())['messages']
    with open('data/derived/trigrams.csv') as f:
        csv_rows = list(csv.reader(f))[1:]
    bodies = {}
    table = []
    for name, message in messages.items():
        rows = message['rows']
        values = []
        for i in range(0, len(rows), 2):
            top, bottom = rows[i:i+2]
            for j in range(0, len(top), 3):
                up = top[j:j+2] + bottom[j:j+1]
                down = bottom[j+1:j+3][::-1] + top[j+2:j+3]
                for kind, digits in [('up', up), ('down', down)]:
                    if not digits:
                        continue
                    assert len(digits) == 3
                    code = ''.join(map(str, digits))
                    v = int(code, 5)
                    t = message['trigrams'][len(values)]
                    assert (t['digits'], t['value'], t['type']) == (digits, v, kind)
                    table.append([name, str(len(values)), str(i//2), kind, code, str(v)])
                    values.append(v)
        assert values == message['values'] and values[1] == 66
        assert sum(map(len, rows)) == 3*len(values)
        bodies[name[0].upper()+name[-1]] = values[1:]
    assert table == csv_rows and tuple(map(len,bodies.values())) == solver.LENGTHS
    ranks = sorted(set(itertools.chain(*bodies.values())))
    assert len(ranks) == 83
    legs = []
    for row in json.loads(ATLAS.read_text())['rows']:
        for name, (a,b) in zip(row['bodies'], row['coordinates']):
            x = bytes(map(ranks.index, bodies[name][a:b]))
            assert list(shape(x)) == row['core_signature']
            legs.append((row['id'], name, a, x))
    assert len(legs) == 36
    return legs


def sample(w, bank):
    case = f'{w}-{bank}'
    if bank == 'A':
        origins = defaultdict(list)
        count = 0
        for pid, name, start, x in atlas():
            for i in range(len(x)-w+1):
                count += 1
                y = shape(x[i:i+w])
                if len(set(y)) <= w-4:
                    origins[y].append([pid, name, start+i])
        return sorted(origins), dict(total=count, eligible=sum(map(len,origins.values())),
            sources=[dict(shape=list(s), legs=origins[s]) for s in sorted(origins)])
    x = bytes([solver.ALPHABET.index(' ')]).join(gate.halves(bank))
    n = len(x)-w+1
    ok = [i for i in range(n) if len(set(x[i:i+w])) <= w-4]
    r = rng('starts',case)
    starts = [r.choice(ok) for _ in range(512)]
    return [shape(x[i:i+w]) for i in starts], dict(total=n, eligible=len(ok), starts=starts)


def offsets(w):
    pref = list(itertools.accumulate(GEAR*3, initial=0))
    wheels = [[(pref[p+i]-pref[p])%83 for i in range(w)] for p in range(17)]
    for p, row in enumerate(wheels):
        assert solver.gear_offsets(p,w) == row
    return wheels


def encode(x, wheels):
    out = []
    for row in wheels:
        d = {}
        last = -1
        pattern = bytearray()
        for a,b in zip(x,row):
            c = (a+b)%83
            if c == last:
                out.append(None)
                break
            pattern.append(d.setdefault(c,len(d)))
            last = c
        else:
            out.append(bytes(pattern))
    return out


def bounds(xs, r, delta=.05/6):
    n = len(xs)
    v = statistics.variance(xs)
    mu = statistics.mean(xs)
    b = math.log(2/delta)
    margin = math.sqrt(2*v*b/n)+7*b/(3*(n-1))
    boots = sorted(sum(r.choices(xs,k=n))/n for _ in range(1999))
    return dict(n=n, mean=mu, variance=v, upper=min(1,mu+margin),
                boot_upper=boots[math.ceil(1999*(1-delta))-1])


def inject(s, r):
    ranks = r.sample(range(83), max(s)+1)
    return bytes(map(ranks.__getitem__,s))


def check(s,x,ys,r):
    for p,y in enumerate(ys):
        direct = gate.encrypt_ranks(x,(p,1,0))
        valid = all(a != b for a,b in zip(direct,direct[1:]))
        assert (shape(direct) if valid else None) == y
        perm = r.sample(range(83),83)
        assert shape([perm[v] for v in direct]) == shape(direct)
    assert shape(inject(s,r)) == s


def run(w,bank):
    start = time.perf_counter()
    case = f'{w}-{bank}'
    wheels = offsets(w)
    r, u = rng('ranks',case), rng('perm',case)
    shapes, meta = sample(w,bank)
    reps = [0.]*512
    means, first, control = [], [], []
    total = Counter()
    histogram = Counter()
    digest = hashlib.sha256()
    for s in shapes:
        samples = []
        for j in range(512):
            while True:
                x = inject(s,r)
                ys = encode(x,wheels)
                counts = Counter(ys)
                k = 17-counts.pop(None,0)
                if k >= 2:
                    break
                total['redrawn'] += 1
            den = math.comb(k,2)
            hit = sum(math.comb(n,2) for n in counts.values())
            keep = counts[s]
            rich = sum(math.comb(n,2) for z,n in counts.items() if max(z)+1 <= w-4)
            digest.update(bytes([k,hit,keep,rich]))
            total.update(dict(valid=den, hits=hit, preserved=math.comb(keep,2),
                              single=keep, phases=k, rich=rich))
            histogram[k] += 1
            samples.append(hit/den)
            reps[j] += hit/den
            if j == 0:
                first.append(hit/den)
                check(s,x,ys,u)
                other = encode(inject(s,u),wheels)
                pairs = [(ys[p],other[q]) for p,q in PAIRS if ys[p] and other[q]]
                if pairs:
                    control.append(sum(a==b for a,b in pairs)/len(pairs))
        means.append(sum(samples)/512)
    units = [v/len(shapes) for v in reps] if bank=='A' else means
    result = dict(meta=meta, shapes=len(shapes), unique=len(set(shapes)),
        draws=len(shapes)*512, counts=total, valid_phases=histogram,
        aliases=[pq for pq in PAIRS if wheels[pq[0]] == wheels[pq[1]]],
        primary=bounds(units,rng('boot',case)), shape_means=means,
        first=statistics.mean(first), independent=statistics.mean(control),
        controls=len(control), digest=digest.hexdigest(), seconds=time.perf_counter()-start)
    print(case, result['primary'],total,len(shapes),result['seconds'],flush=True)
    (OUT/f'{case}.json').write_text(json.dumps(result,indent=1)+'\n')


if __name__ == '__main__':
    assert shape([5,2,5]) == shape([6,7,6]) != shape([6,7,8])
    assert encode([0,76,0],offsets(3))[0] is None
    for width in (24,26):
        for bank in ('A','EN','FI'):
            run(width,bank)
