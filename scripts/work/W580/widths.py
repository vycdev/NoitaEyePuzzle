from functools import lru_cache
import time, csv, json, itertools as it
from collections import Counter
from test import OUT, inputs, frame, NAMES
from extend import mtf, replay_mtf, gaps
from trim import inverse

def summary(edges,n):
    edges=set(map(tuple,edges))
    few={0:0}
    widest={0:n}
    for i,j in sorted(edges):
        few[j]=min(few.get(j,n+1),few[i]+1)
        widest[j]=max(widest.get(j,0),min(widest[i],n if j==n else j-i))
    minimum=few.get(n)
    bound=widest.get(n,0)
    # Backward reachable within t edges and with a threshold.
    def reach(width):
        seen={n}
        for t in range(1,n+1):
            more={i for i,j in edges if j in seen and (j==n or j-i>=width)}
            if 0 in more: return t
            if more<=seen: return None
            seen.update(more)
    assert minimum==reach(2)
    if bound: assert reach(bound)
    if bound<n: assert not reach(max(2,bound+1))
    widths=[w for w in range(2,n+1) if all((i,min(n,i+w)) in edges for i in range(0,n,w))]
    return minimum,bound,widths

def main():
    start=time.perf_counter()
    bodies,_,_=inputs()
    groups={name:[] for name in NAMES}
    with open('data/derived/trigrams.csv') as f:
        for row in csv.DictReader(f):
            groups[row['message']].append(int(row['row_pair']))
    tiny=[]
    for n in range(1,4):
        for k in (0,3):
            tiny.append([n,k,sum(bool(gaps(bytes(w),k)) for w in it.product((2,4,6),repeat=n)),3**n])
    print(tiny)
    rows=[]
    for a in json.loads((OUT/'blocks.json').read_text())['rows']:
        p,d,r=[a[u] for u in ('pipeline','drop','reverse')]
        packet=[frame(b,(d,r,0)) for b in bodies]
        n=max(map(len,packet))
        @lru_cache(maxsize=16384)
        def decode(part):
            x=mtf(part,p)
            assert x==replay_mtf(part,p)
            return bytes(2*v for v in x)
        physical=[]
        for name,b in zip(NAMES,packet):
            parts=[]
            labels=groups[name][1+d:][::-1 if r else 1]
            assert len(labels)==len(b)
            for _,g in it.groupby(zip(labels,b),key=lambda q:q[0]):
                parts.append(decode(bytes(v for _,v in g)))
            physical.append(parts)
        first={w:decode(packet[0][:w]) for w in range(2,n+1)}
        stats=[]
        for k,(cnt,edges) in enumerate(a['modes']):
            m,bound,widths=summary(edges,n)
            assert bool(cnt)==bool(m)
            fixed=[]
            for w,x in first.items():
                if not inverse(x,2*k+1): continue
                if all(inverse(decode(b[i:i+w]),2*k+1) for b in packet for i in range(0,len(b),w)):
                    fixed.append(w)
            assert fixed==widths
            phys=[all(gaps(x,k) for x in parts) for parts in physical]
            assert phys==[all(inverse(x,2*k+1) for x in parts) for parts in physical]
            stats.append([m,bound,widths,sum(phys)])
        print(p,d,r,min((s[0] for s in stats if s[0]),default=None),max(s[1] for s in stats),
              sorted(set(w for s in stats for w in s[2])),max(s[3] for s in stats),flush=True)
        rows.append(dict(pdr=[p,d,r],stats=stats))
    report=dict(seconds=time.perf_counter()-start,tiny=tiny,rows=rows)
    (OUT/'widths.json').write_text(json.dumps(report))
    print(report['seconds'])

if __name__=='__main__': main()
