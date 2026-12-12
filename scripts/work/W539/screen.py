"""Run from repo root with python3 -B. No deck construction on real data."""
import csv
import hashlib
import itertools as it
import json
import math
import random
import sys
import time
from pathlib import Path

OUT = Path('results/work/W539')
LENGTHS = [98,102,117,101,136,123,118,119,113]
NAMES = ['east1','west1','east2','west2','east3','west3','east4','west4','east5']
MENU = sorted({v[i:]+v[:i] for w in ('FB','FFB','FBB','FFBB')
               for v in (w,w[::-1]) for i in range(len(w))})
ALL = MENU + ['F','B']


def eyes():
    sys.path.insert(0,'scripts')
    import corpus
    data = json.loads(Path('data/derived/messages.json').read_text())['messages']
    with open('data/derived/trigrams.csv') as f:
        csv_rows = list(csv.DictReader(f))
    packet = []
    for name,length in zip(NAMES,LENGTHS):
        d = data[name]
        rows = d['rows']
        assert corpus.triangles(rows) == d['trigrams']
        # Sort physical cells by triangle and within-triangle digit.
        cells = {}
        for r,row in enumerate(rows):
            for c,digit in enumerate(row):
                j = 2*(c//3) + int(c%3 + r%2 >= 2)
                order = (r%2,c) if j%2 == 0 else (-int(r%2),-c)
                cells.setdefault((r//2,j),[]).append((order,str(digit)))
        records = [row for row in csv_rows if row['message']==name]
        assert len(records)==len(cells)==length+1
        values = []
        for i,((pair,j),items) in enumerate(sorted(cells.items())):
            digits = ''.join(v for _,v in sorted(items))
            assert len(digits)==3
            value = int(digits,5)
            assert records[i] == dict(message=name,index=str(i),row_pair=str(pair),
                                      type=('up','down')[j%2],digits_base5=digits,value=str(value))
            values.append(value)
        assert values==d['values'] and values[1]==66
        packet.append(values[1:])
    assert len(set(it.chain(*packet)))==83 and len(csv_rows)==sum(LENGTHS)+9
    return packet


def demands(packet,w,n=83):
    # Records: inclusive low/high, panel, clock, previous clock (-1 for new).
    out = []
    for p,row in enumerate(packet):
        last = {}
        for t,g in enumerate(row):
            a = last.get(g,-1)
            side = w[a%len(w)] if a>=0 else 'F'
            k = sum(j>a and w[j%len(w)]==side for j in last.values())
            if a<0:
                lo,hi = k,n-1-len(last)+k
            else:
                lo = hi = k if side=='F' else n-1-k
            out.append((lo,hi,p,t,a))
            last[g] = t
    return out


def piles(packet,w,n=83):
    out = []
    for p,row in enumerate(packet):
        front,back = [],[]
        for t,g in enumerate(row):
            if g in front or g in back:
                pile = front if g in front else back
                i = pile.index(g)
                lo = hi = i if pile is front else n-1-i
                pile.pop(i)
                a = t-1-row[:t][::-1].index(g)
            else:
                lo,hi,a = len(front),n-1-len(back),-1
            out.append((lo,hi,p,t,a))
            (front if w[t%len(w)]=='F' else back).insert(0,g)
    return out


def solve(rows):
    forced = {}
    for d in rows:
        if d[-1]>=0:
            forced.setdefault(d[0],d)
    points = set(forced)
    witnesses = list(forced.values())
    for d in sorted(rows,key=lambda x:x[1]):
        if not any(d[0]<=r<=d[1] for r in points):
            points.add(d[1])
            witnesses.append(d)
    return dict(returns=len(forced),complete=len(points),points=sorted(points),
                witnesses=sorted(witnesses))


def verify(rows,solution,n=83):
    left = n
    count = 0
    for lo,hi,*_ in sorted(rows,reverse=True):
        assert 0<=lo<=hi<n
        if hi<left:
            left = lo
            count += 1
        assert any(lo<=r<=hi for r in solution['points'])
    cert = solution['witnesses']
    assert all(x in rows for x in cert)
    assert all(a[1]<b[0] for a,b in zip(cert,cert[1:]))
    assert len(cert)==count==len(solution['points'])==solution['complete']
    assert len({hi for lo,hi,p,t,a in rows if a>=0})==solution['returns']


def exhaustive():
    stats = []
    for n in range(1,7):
        total = patterns = 0
        subsets = [set(s) for k in range(n+1) for s in it.combinations(range(n),k)]
        for length in range(6):
            for w in it.product('FB',repeat=length):
                observed = {}
                # Identity deck, canonicalize card names by first use.
                for sites in it.product(range(n),repeat=length):
                    deck = list(range(n))
                    ids = {}
                    word = []
                    for side,r in zip(w,sites):
                        g = deck.pop(r)
                        deck.insert(0 if side=='F' else n-1,g)
                        word.append(ids.setdefault(g,len(ids)))
                    observed.setdefault(tuple(word),set()).add(sites)
                    total += 1
                for word,walks in observed.items():
                    ds = demands([word],w,n)
                    assert ds==piles([word],w,n)
                    assert walks==set(it.product(*(range(a,b+1) for a,b,*_ in ds)))
                    best = solve(ds)
                    verify(ds,best,n)
                    assert next(len(s) for s in subsets if any(s.issuperset(v) for v in walks))==best['complete']
                    patterns += 1
        stats.append([n,total,total*math.factorial(n),patterns])
    return stats


def rng(arm,i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W539|{arm}|{i}'.encode()).digest(),'big'))


def plant(k,w,i):
    rand = rng(f'{k}-{w}',i)
    bank = sorted(rand.sample(range(83),k))
    deck = list(range(83))
    rand.shuffle(deck)
    start = rand.choice(bank)
    j = deck.index(66)
    deck[start],deck[j] = deck[j],deck[start]
    packet = []
    sites = []
    for length in LENGTHS:
        d = deck.copy()
        row = []
        for t in range(length):
            r = rand.choice(bank) if t else start
            while row and d[r]==row[-1]:
                r = rand.choice(bank)
            row.append(d.pop(r))
            d.insert(0 if w[t%len(w)]=='F' else 82,row[-1])
            sites.append(r)
        packet.append(row)
    ds = demands(packet,w)
    assert ds==piles(packet,w)
    assert all(a<=r<=b for (a,b,*_),r in zip(ds,sites))
    sol = solve(ds)
    verify(ds,sol)
    assert sol['complete']<=k and set(sites)<=set(bank)
    return packet,[sol['returns'],sol['complete'],len(set(sites))]


def shuffle(packet,rand):
    out = []
    for row in packet:
        tail = row[1:]
        while True:
            rand.shuffle(tail)
            x = [row[0]]+tail
            if all(a!=b for a,b in zip(x,x[1:])):
                out.append(x)
                break
    return out


def minimum(packet):
    # Complementing the end word reflects all positions.
    best = 83
    for w in MENU:
        if w[0]=='B':
            continue
        required = set()
        intervals = []
        for row in packet:
            f,b = [],[]
            for t,g in enumerate(row):
                if g in f:
                    j = f.index(g)
                    required.add(j)
                    f.pop(j)
                elif g in b:
                    j = b.index(g)
                    required.add(82-j)
                    b.pop(j)
                else:
                    intervals.append((82-len(b),len(f)))
                (f if w[t%len(w)]=='F' else b).insert(0,g)
        mask = sum(1<<j for j in required)
        missing = [(hi,lo) for hi,lo in intervals if mask>>lo & ((2<<(hi-lo))-1)==0]
        last = -1
        for hi,lo in sorted(missing):
            if last<lo:
                required.add(hi)
                last = hi
        best = min(best,len(required))
    return best


def controls():
    out = {}
    for k in (27,30):
        cases = []
        for w in ALL:
            for i in range(2):
                packet,counts = plant(k,w,i)
                case = dict(word=w,trial=i,known=counts)
                if w in MENU:
                    neg = shuffle(packet,rng(f'neg-{k}-{w}',i))
                    for arm,x in [('pos',packet),('neg',neg)]:
                        observed = minimum(x)
                        assert observed==min(solve(demands(x,v))['complete'] for v in MENU)
                        rand = rng(f'{arm}-null-{k}-{w}',i)
                        sims = [minimum(shuffle(x,rand)) for _ in range(199)]
                        p = (1+sum(y<=observed for y in sims))/200
                        case[arm] = [observed,min(sims),max(sims),p,observed<=k and p<=.05]
                cases.append(case)
        out[k] = cases
        print(k,[sum(c[a][-1] for c in cases if a in c) for a in ('pos','neg')],flush=True)
    return out


def screen():
    packet = eyes()
    out = {}
    for w in ALL:
        ds = demands(packet,w)
        replay = piles(packet,w)
        assert replay==ds
        sol = solve(ds)
        verify(replay,sol)
        sol['repeat_events'] = sum(a>=0 for *_,a in ds)
        sol['panels'] = [solve([r for r in ds if r[2]==p])['complete'] for p in range(9)]
        out[w] = sol
        print(w,sol['repeat_events'],sol['returns'],sol['complete'],sol['panels'])
    assert minimum(packet)==min(out[w]['complete'] for w in MENU)
    return out


if __name__=='__main__':
    for job in sys.argv[1:]:
        start = time.perf_counter()
        data = dict(exhaustive=exhaustive,controls=controls,screen=screen)[job]()
        elapsed = time.perf_counter()-start
        (OUT/('benchmark.json' if job=='controls' else job+'.json')).write_text(json.dumps(dict(seconds=elapsed,data=data))+'\n')
        print(job,elapsed,data if job=='exhaustive' else '',flush=True)
