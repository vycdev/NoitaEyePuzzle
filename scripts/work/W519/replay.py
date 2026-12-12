"""Independent CSV, closed-form position map and Fisher-Yates audit."""
from collections import Counter
import csv
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
from random import Random
from time import perf_counter

ROOT = Path('results/work/W519')
ABC = 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ '
ABC += ''.join(chr(i) for i in range(33,127) if not 65<=i<=90)[:53]
SHIFTS = [4,13,19,4,17,19,7,4,11,0,1,14,17,0,19,14,17,24,4,13,19,4,17,19,7,4,1,0,18,4]


def source():
    bodies = {}
    with open('data/derived/trigrams.csv') as f:
        for record in csv.DictReader(f):
            v = int(record['digits_base5'],5)
            row = bodies.setdefault(record['message'],[])
            assert len(row)==int(record['index']) and v==int(record['value'])
            row.append(v)
    chart = sorted({v for r in bodies.values() for v in r[1:]})
    assert len(chart)==83
    return [r[:2] for r in bodies.values()], [[chart.index(v) for v in r[2:]] for r in bodies.values()],chart


def destination(j,n,k,m):
    key = 'LABORATORY' if k=='L' else 'BASE'
    w = len(key)
    y,x = divmod(j,w)
    before = [i for i in range(w) if (key[i],i)<(key[x],x)]
    q,r = divmod(n,w)
    off = len(before)*q+sum(i<r for i in before)
    if m=='Z' and len(before)%2:
        y = q+(x<r)-1-y
    return off+y


@lru_cache(None)
def positions(n,a):
    indices = []
    for i in range(n):
        j = i
        for k,m in zip(a[::2],a[1::2]):
            j = destination(j,n,k,m)
        indices.append((j,SHIFTS[i%30]))
    assert sorted(j for j,_ in indices)==list(range(n))
    return indices


def permute(rows,seed,keep,marker):
    rng = Random(int(sha256(seed.encode()).hexdigest(),16))
    packet = []
    for row in rows:
        while True:
            x = row[:]
            for j in range(len(x)-1,keep,-1):
                k = keep+rng.randrange(j+1-keep)
                x[k],x[j] = x[j],x[k]
            if x[0]!=marker and not any(x[j-1]==x[j] for j in range(1,len(x))):
                assert sorted(row)==sorted(x) and row[:keep]==x[:keep]
                packet.append(x)
                break
    return packet


def scan(rows,menu,retain=False):
    by_arm,lines = {},{}
    for a in menu:
        scores,output = [],[]
        for row in rows:
            run = high = 0
            s = []
            for j,v in positions(len(row),a):
                x = (row[j]-v)%83
                if retain:
                    s.append(ABC[x])
                if x<30:
                    run += 1
                    if run>high:
                        high = run
                else:
                    run = 0
            scores.append(high)
            if retain:
                output.append(''.join(s))
        by_arm[a] = scores
        if retain:
            lines[a] = output
    return by_arm,lines


def ties(lines,high):
    ans = []
    for a,panels in lines.items():
        for i,s in enumerate(panels):
            for j in range(len(s)-high+1):
                if set(s[j:j+high])<=set(ABC[:30]):
                    ans.append([a,i,j,s[j:j+high]])
    return ans


def main():
    start = perf_counter()
    r = json.loads((ROOT/'trial.json').read_text())
    frames,rows,chart = source()
    assert frames==r['frames'] and chart.index(66)==r['marker']
    menu = r['arms']
    for n in range(1,137):
        for a in menu:
            positions(n,a)
    table,lines = scan(rows,menu,True)
    assert table==r['scores'] and lines==r['texts']
    assert len({tuple(x) for x in lines.values()})==12
    doubles = {a:v for a,v in lines.items() if len(a)==4}
    shared = {a:v for a,v in doubles.items() if a[1]==a[3]}
    stats = {}
    for key,subset in [('all',lines),('double',doubles),('shared',shared)]:
        h = max(max(table[a]) for a in subset)
        stats[key] = ties(subset,h)
    print(stats)
    for label,keep,reps in [('N',0,199),('N24',23,999)]:
        hist = Counter()
        best,ids,selected = 0,[],{}
        for i in range(reps):
            null = permute(rows,f'W519|{label}|{i}',keep,chart.index(66))
            scores,_ = scan(null,menu)
            vals = [max(v) for v in scores.values()]
            if label=='N':
                assert vals==r['maxima'][i]
            h = max(vals)
            hist[h] += 1
            if h>best:
                best = h
                ids = []
                _,selected = scan(null,[a for a,v in scores.items() if max(v)==best],True)
            if h==best:
                ids.append(i)
        hits = sum(v for k,v in hist.items() if k>=r['score'])
        info = dict(hist=dict(sorted(hist.items())),ids=ids,high=best,ties=ties(selected,best),
                    hits=hits,p=(hits+1)/(reps+1))
        print(label,info,flush=True)
        if label=='N':
            assert selected==r['top']['lines'] and hits==r['hits']
        else:
            info['selected'] = selected
        stats[label] = info
    stats['seconds'] = perf_counter()-start
    print(stats['seconds'])
    (ROOT/'audit.json').write_text(json.dumps(stats,ensure_ascii=False)+'\n')


if __name__=='__main__':
    main()
