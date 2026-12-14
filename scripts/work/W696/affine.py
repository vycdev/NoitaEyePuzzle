"""Finite rank-order stress test using the two exact native traversals."""
from collections import Counter
import json
from math import gcd
import random
import tempfile
import time

from checks import emit
from edit import TMP, build, run, ticket, packet
import inputs as inp


def orders(b):
    return [b.read, sorted(b.read), sorted(b.read,key=inp.D.__getitem__),
            sorted(b.read,key=inp.D.index)]


def menu(b):
    n = b.n
    abc,_,freq,_ = inp.alphabets(n)
    for i,base in enumerate(orders(b)):
        for letters in [abc,freq]:
            ranks = [letters.index(c) for c in abc]
            for u in range(1,n):
                if gcd(u,n)!=1:
                    continue
                for v in range(n):
                    names = bytes(base[(u*r+v)%n] for r in ranks)
                    # Construct the inverse ordering independently.
                    inv = pow(u,-1,n)
                    assert bytes(names[abc.index(letters[((j-v)*inv)%n])]
                                 for j in range(n)) == bytes(base)
                    yield i,u,v,names


def preflight(exe, text, n, tables, wire):
    rng = random.Random(696)
    items = []
    tests = Counter()
    b = next(b for b in tables.values() if b.n==n)
    for z,base in enumerate(orders(b)):
        for safe in [0,1]:
            for code in (0,2):
                names = next(x for i,u,v,x in menu(b) if i==z and u>1 and v==n//2
                             and x[n-1]!=base[n-1])
                if code==2:
                    freq = inp.alphabets(n)[2]
                    names = bytes(names[freq.index(c)] for c in inp.alphabets(n)[0])
                key = {p:rng.choice(b.direct[safe][p]) for p in names}
                src = [text[:24],text[-20:]]
                ct = [emit(inp.D,names,b,w,key) for w in src]
                items.append(ticket(b,names,inp.D,safe,0,ct,src))
                tests[z] += 1
    results,_ = run(exe,packet(83,n,24,text,items))
    assert len(items)==len(results) and all(v[11]>0 and not v[13] for v in results)
    return tests


def arm(exe, text, n, tables, rows, plain):
    start = time.perf_counter()
    ct,_ = inp.panels()
    wire = [ct[0][:24],ct[1][:20]]
    tests = preflight(exe,text,n,tables,wire)
    old = {(i,j):x[0] for i,j,x in json.loads((inp.OUT/'eye.json').read_text())['settings']}
    totals = Counter()
    hist = [Counter(),Counter()]
    records = []
    batch = []
    info = []
    def flush():
        if not batch:
            return
        result,elapsed = run(exe,packet(83,n,24,text,batch))
        assert len(result)==len(batch)
        totals['scan_s'] += elapsed
        for (row,j),v in zip(info,result):
            if j>=0 and plain:
                baseline = old[row,j]
                assert [v[3],v[8]] == [a['passed'] for a in baseline]
                totals['primary_checks'] += 1
            totals['tested'] += 1
            for side,h in enumerate(hist):
                h[v[side*5]] += 1
                totals['strings'+str(side)] += v[3+5*side]
            totals['joint'] += v[11]>0
            totals['pairs'] += v[11]
            totals['checks'] += v[10]
            totals['caps'] += v[-1]
        batch.clear()
        info.clear()
    for r in rows:
        b = tables[r['tag']]
        if b.n != n:
            continue
        base = inp.namings(b.n,b.read)
        seen = set()
        count = 0
        for category,u,v,names in menu(b):
            count += 1
            if names in seen:
                continue
            seen.add(names)
            info.append((r['idx'],base.index(names) if names in base else -1))
            batch.append(ticket(b,names,inp.D,r['safe'],0,wire))
        assert set(base)<=seen
        records.append([r['idx'],count,len(seen)])
        totals['nominal'] += count
        if len(batch)>=35000:
            flush()
    flush()
    return dict(preflight=tests,stats=totals,depths=hist,rows=records,
                seconds=time.perf_counter()-start)


def main():
    start = time.perf_counter()
    TMP.mkdir(parents=True,exist_ok=True)
    tables,_ = inp.banks()
    rows,_ = inp.selected(tables)
    with tempfile.TemporaryDirectory(dir=TMP) as work:
        exe = build(work,'edit')
        result = {}
        for n in inp.BOOKS:
            text = inp.source(n)[0]
            for plain in [True,False]:
                key = str(n)+('_original' if plain else '_letters')
                source = text if plain else text.replace(bytes([n-1]),b'')
                trial = arm(exe,source,n,tables,rows,plain)
                result[key] = trial
                print(key,trial['stats'],trial['depths'],trial['seconds'],flush=True)
                result['total_s'] = time.perf_counter()-start
                inp.save('affine.json',result)


if __name__ == '__main__':
    main()
