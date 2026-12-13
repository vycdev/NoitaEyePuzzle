"""Independent CSV route, fixed-point/cycle certificates and table inversion."""
from collections import Counter
import csv, json, hashlib, random, time
from pathlib import Path
out=Path('results/work/W580')

def load():
    with open('data/derived/trigrams.csv') as f:
        panels={}
        for row in csv.DictReader(f):
            v=int(row['digits_base5'],5)
            panels.setdefault(row['message'],[]).append(v)
    order=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
    return [panels[p][1:] for p in order],[panels[p][0] for p in order]

def cycles(last):
    # F to L via queues, then decompose every orbit.
    pos={}
    for j,c in enumerate(last): pos.setdefault(c,[]).append(j)
    nxt=[i for c in sorted(pos) for i in pos[c]]
    seen=set()
    lengths=[]
    for j in range(len(nxt)):
        if j in seen: continue
        i=j
        size=0
        while i not in seen:
            seen.add(i)
            size+=1
            i=nxt[i]
        assert i==j
        lengths.append(size)
    return sorted(lengths)

def invert(last,g):
    rows=[()] * len(last)
    for _ in last:
        rows=sorted((c,)+row for c,row in zip(last,rows))
    w=rows[g]
    assert w[-1]==last[g] and rows==sorted(w[j:]+w[:j] for j in range(len(last)))
    assert [r[-1] for r in rows]==last
    return w[:-1]

def audit(bodies,raw,eye):
    reports=[]
    for i,expected in enumerate(eye['gaps']):
        stats=[]
        for b,v,want in zip(bodies,raw,expected):
            x=b[i//4:][::-1 if i&2 else 1]
            mark=125 if i&1 else -1
            counts=[]
            found=[]
            raw_cycles=None
            for g in range(len(x)+1):
                last=x[:g]+[mark]+x[g:]
                lengths=cycles(last)
                counts.append(len(lengths))
                if g==v: raw_cycles=lengths
                if len(lengths)==1:
                    found.append(g)
                    invert(last,g)
            assert found==want
            assert all(abs(a-c)==1 for a,c in zip(counts,counts[1:]))
            stats.append(dict(cycles=counts,raw_cycle_lengths=raw_cycles))
        reports.append(stats)
    return reports

def null_replay(bodies,raw,eye):
    # Inverse LF, stable argsort of L. Move the marker down one
    # row at a time by swapping adjacent *values* in inverse LF.
    def gaps(x,high):
        n=len(x)
        perm=[i+1 for i in sorted(range(n),key=x.__getitem__)]
        m=n if high else 0
        perm.insert(m,0)
        where=[0]*(n+1)
        for j,k in enumerate(perm): where[k]=j
        ok=set()
        for g in range(n+1):
            p=perm[0]
            count=1
            while p:
                p=perm[p]
                count+=1
            if count==n+1: ok.add(g)
            if g<n:
                a=where[g+1]
                perm[a],perm[m]=g,g+1
        return ok
    for i,expected in enumerate(eye['null']):
        r=random.Random(int(hashlib.sha256(f'W580|N1|{i}'.encode()).hexdigest(),16))
        packet=[]
        for b in bodies:
            while True:
                tail=b[1:]
                r.shuffle(tail)
                x=[66]+tail
                if all(x[j]!=x[j-1] for j in range(1,len(x))): break
            packet.append(x)
        maxima=[0,0]
        for j in range(8):
            row=[gaps(b[j//4:][::-1 if j&2 else 1],j&1) for b in packet]
            maxima[0]=max(maxima[0],sum(1 for g in row if g))
            maxima[1]=max(maxima[1],sum(v in g for v,g in zip(raw,row)))
        assert maxima==expected

if __name__=='__main__':
    t=time.perf_counter()
    bodies,raw=load()
    eye=json.loads((out/'eye.json').read_text())
    assert raw==eye['raw']
    reports=audit(bodies,raw,eye)
    null_replay(bodies,raw,eye)
    elapsed=time.perf_counter()-t
    (out/'replay.json').write_text(json.dumps(dict(seconds=elapsed,reports=reports)))
    print('replay passed',elapsed)
