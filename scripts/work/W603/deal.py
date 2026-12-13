"""Literal W603 and controls. Run with python3 -B from the root."""
import csv
import hashlib
import itertools
import json
import random
import re
import sys
import time
from collections import Counter
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'results/work/W603'
BULK = ROOT / 'generated/work_W603'
sys.path[:0] = [str(ROOT/'scripts'), str(ROOT/'scripts/work/W372')]
import corpus
from samples import audit_books
from solver import ALPHABET, LENGTHS, HEAD

D = (0, 3, 1, 4, 2)
MENU = list(itertools.product(range(1,4), (False,True), (1,-1)))
LENS = tuple(n-1 for n in LENGTHS)
SIZES = sorted(set(LENS) | {24,25,26,124,125,126})
assert ALPHABET[:30] == HEAD and len(set(ALPHABET)) == len(ALPHABET) == 83


def pin(path):
    data = path.read_bytes()
    return [len(data), hashlib.sha256(data).hexdigest()]


def inputs():
    base = ROOT/'data/derived'
    msg = json.loads((base/'messages.json').read_text())
    assert tuple(map(msg['orientation_labels'].index, 'center down up left right'.split())) == D
    with (base/'trigrams.csv').open() as f:
        rows = list(csv.reader(f))[1:]
    raw, check = [], []
    for name in corpus.NAMES:
        m = msg['messages'][name]
        assert corpus.triangles(m['rows']) == m['trigrams']
        values = []
        for j in range(0,len(m['rows']),2):
            a,b = m['rows'][j:j+2]
            for i in range(0,len(a),3):
                chunk = a[i:i+2]+b[i:i+1]+b[i+1:i+3][::-1]+a[i+2:i+3]
                assert len(chunk) in (3,6)
                for k in range(0,len(chunk),3):
                    digits = ''.join(map(str,chunk[k:k+3]))
                    v = int(digits,5)
                    check.append([name,str(len(values)),str(j//2),'down' if k else 'up',digits,str(v)])
                    values.append(v)
        assert values == m['values']
        raw.append(values)
    assert rows == check
    chart = sorted({v for r in raw for v in r[1:]})
    assert len(chart)==83
    bodies = [[chart.index(v) for v in r[1:]] for r in raw]
    assert all(r[0]==66 and clean(r[1:]) for r in bodies)
    assert tuple(map(len,bodies))==LENGTHS
    return raw, chart, [r[1:] for r in bodies]


def clean(row):
    return all(a!=b for a,b in zip([66]+row,row))


@lru_cache(None)
def route(n,d,inv,order=D):
    p = sorted(range(n),key=lambda i: tuple(order.index(i//5**j%5) for j in range(d)))
    return sorted(range(n),key=p.__getitem__) if inv else p


def pile(row,d,inv=False,order=D):
    if not d:
        return list(row)
    bins = [[] for _ in range(5)]
    if not inv:
        for i,v in enumerate(row):
            bins[i%5].append(v)
        return [v for j in order for v in pile(bins[j],d-1,False,order)]
    start = 0
    for j in order:
        size = len(range(j,len(row),5))
        bins[j] = pile(row[start:start+size],d-1,True,order)
        start += size
    return [bins[i%5][i//5] for i in range(len(row))]


KEY = [int(''.join(map(str,D[i:]+D[:i])),5) for i in range(5)]


def emit(row,setting):
    d,inv,s = setting
    key = 0
    for v in D:
        key = key*5+v
    wire = []
    for v in pile(row,d,inv):
        wire.append((v+s*key)%83)
        first, rest = divmod(key,625)
        key = rest*5+first
    return wire


def decode(row,setting):
    d,inv,s = setting
    return [(row[t]-s*KEY[t%5])%83 for t in route(len(row),d,not inv)]


def controls():
    books = audit_books()
    counts = Counter()
    for n in SIZES:
        for setting in MENU:
            d,inv,s = setting
            path = route(n,d,inv)
            assert pile(list(range(n)),d,inv)==path
            for x in range(83):
                source = [(x+i)%83 for i in range(n)]
                assert decode(emit(source,setting),setting)==source
                counts['rank'] += 1
            for lang,book in books.items():
                source = list(book[1][:n])
                assert len(source)==n
                wire = emit(source,setting)
                assert decode(wire,setting)==source
                counts[lang] += 1
                for i in range(n):
                    bad = wire.copy()
                    bad[i]=(bad[i]+1)%83
                    want = source.copy()
                    want[path[i]]=(want[path[i]]+1)%83
                    assert decode(bad,setting)==want
                    counts['edits'] += 1
    return counts


def audit():
    out = {}
    for sizes in [(n,) for n in SIZES]+[LENS]:
        paths = [tuple(tuple(route(n,d,inv)) for n in sizes) for d,inv,_ in MENU[::2]]
        out[str(sizes)] = dict(fixed=[sum(i==v for p in path for i,v in enumerate(p)) for path in paths],
                               unique=len(set(paths)), aliases=[paths.index(p) for p in paths])
    return out


def draw(packet,rep,arm='N',stride=1):
    seed = hashlib.sha256(f'W603|{arm}|{rep}'.encode()).digest()
    rng = random.Random(int.from_bytes(seed,'big'))
    rows, counts = [], []
    for row in packet:
        attempts = 0
        while True:
            attempts += 1
            x = row.copy()
            for j in range(stride):
                part = x[j::stride]
                rng.shuffle(part)
                x[j::stride] = part
            if clean(x):
                break
        assert Counter(x)==Counter(row)
        rows.append(x)
        counts.append(attempts)
    return rows,counts


def longest(row):
    peak = run = 0
    for v in row:
        run = run+1 if v<30 else 0
        if run>peak:
            peak=run
    assert peak==max([0]+[len(m) for m in re.findall('[A-ZÅÄÖ ]+',render(row))])
    return peak


def render(row):
    return ''.join(ALPHABET[x] for x in row)


def evaluate(packet,frame=None):
    outputs,scores = [],[]
    for setting in MENU:
        rows = [decode(x,setting) for x in packet]
        for j,row in enumerate(rows):
            rebuilt = emit(row,setting)
            assert rebuilt == packet[j]
            if frame:
                raw,chart = frame
                assert [raw[j][0],chart[66]]+[chart[v] for v in rebuilt]==raw[j]
        outputs.append(tuple(map(render,rows)))
        scores.append(list(map(longest,rows)))
    return scores,outputs


def main():
    start = time.monotonic()
    report = dict(settings=MENU,key=KEY,controls=controls(),routes=audit())
    print(report)
    raw,chart,packet = inputs()
    actual,outputs = evaluate(packet,(raw,chart))
    score = max(map(max,actual))
    maxima,tries = [], []
    best = None
    for rep in range(199):
        rows,counts = draw(packet,rep)
        tries.append(counts)
        values,texts = evaluate(rows)
        maxima.append(max(map(max,values)))
        for k,runs in enumerate(values):
            candidate = (max(runs),-k,-rep)
            if best is None or candidate>best:
                best = candidate
                winner = texts[k]
    report.update(scores=actual,distinct=len(set(outputs)),score=score,attempts=tries,
                  maxima=maxima,tail=(1+sum(v>=score for v in maxima))/200,
                  null=[best[0],-best[1],-best[2]],markers=[r[0] for r in raw],chart=chart)
    BULK.mkdir(parents=True,exist_ok=True)
    path = BULK/'read.txt'
    with path.open('w') as f:
        for i,rows in enumerate(outputs+[winner]):
            if i<12 and rows in outputs[:i]:
                continue
            print('setting',i if i<12 else report['null'],file=f)
            for name,line in zip(corpus.NAMES,rows):
                print(name,'|'+line+'|',file=f)
    report['read.txt'] = pin(path)
    report['seconds'] = time.monotonic()-start
    (OUT/'primary.json').write_text(json.dumps(report,indent=1)+'\n')
    print({k:v for k,v in report.items() if k not in ('routes','attempts','maxima','chart')})


if __name__=='__main__':
    main()
