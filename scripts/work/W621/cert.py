"""Small equality-only contradictions for fixed starts."""
from collections import defaultdict, Counter
import itertools as it
import time, json
import link as c
import replay


def windows(rows,n):
    return [(p,j,x[j:j+n]) for p,x in rows.items() for j in range(len(x)+1-n)]


def local(s,rows):
    edges=[(i,j) for i in range(len(s)) for j in range(i+1,len(s)) if s[i]==s[j]]
    w=windows(rows,len(s))
    ids={edge:sum(1<<k for k,(_,_,x) in enumerate(w) if x[edge[0]]==x[edge[1]]) for edge in edges}
    return edges,ids,len(w)


def cross(a,b,rows):
    edges=c.transfers(a,b)['clean']
    left=windows(rows,len(a[0]));right=windows(rows,len(b[0]))
    n=len(left)*len(right)
    groups=defaultdict(list)
    for k,(q,_,y) in enumerate(right):
        for j in {j for i,j in edges}:groups[j,y[j]].append((k,q))
    ids={}
    for i,j in edges:
        bits=bytearray((n+7)//8)
        for h,(p,_,x) in enumerate(left):
            for k,q in groups[j,x[i]]:
                if p!=q:
                    v=h*len(right)+k
                    bits[v>>3]|=1<<(v&7)
        ids[i,j]=int.from_bytes(bits,'little')
    return edges,ids,sum(p!=q for p,_,_ in left for q,_,_ in right)


def count(rows,al,bl,edges,trim=False):
    a0=0;b0=0
    if trim:
        if bl:
            a0=min(i for i,j in edges);b0=min(j for i,j in edges)
            al=max(i for i,j in edges)-a0+1
            bl=max(j for i,j in edges)-b0+1
        else:
            a0=b0=min(i for i,j in edges)
            al=max(j for i,j in edges)-a0+1
    if not bl:
        return sum(all(x[i-a0]==x[j-b0] for i,j in edges) for _,_,x in windows(rows,al))
    # Count by tuple of required labels on the left vs independently built right tuple.
    right=defaultdict(Counter)
    for q,_,y in windows(rows,bl):right[tuple(y[j-b0] for i,j in edges)][q]+=1
    return sum(sum(n for q,n in right.get(tuple(x[i-a0] for i,j in edges),{}).items() if p!=q)
               for p,_,x in windows(rows,al))


def prove(a,b,rows):
    s=a[0]
    m=len(s);n=len(b[0]) if b else 0
    edges,ids,total=cross(a,b,rows) if b else local(s,rows)
    checks=Counter()
    for k in range(1,len(edges)+1):
        for combo in it.combinations(edges,k):
            if b and len({s[i] for i,j in combo})!=k:continue
            bits=ids[combo[0]]
            for edge in combo[1:]:bits &= ids[edge]
            checks[k]+=1
            if bits:continue
            assert not count(rows,m,n,combo)
            trim=count(rows,m,n,combo,True)
            dropped=[]
            for h in range(k):
                keep=combo[:h]+combo[h+1:]
                val=count(rows,m,n,keep)
                mask=None
                for edge in keep:mask=ids[edge] if mask is None else mask&ids[edge]
                assert val>0 and val==(total if mask is None else bin(mask).count('1'))
                dropped.append(val)
            return dict(total=total,available=len(edges),tried=checks,certificate=combo,dropped=dropped,trim=trim)
    return dict(total=total,available=len(edges),tried=checks,certificate=None)


if __name__=='__main__':
    start=time.monotonic()
    rows=replay.read()
    arms=[]
    for a,b in c.menu(c.source()):
        d=[prove(a,None,rows),prove(b,None,rows),prove(a,b,rows)]
        print(d,flush=True)
        arms.append(d)
    (c.OUT/'cert.json').write_text(json.dumps(dict(arms=arms,seconds=time.monotonic()-start),indent=1)+'\n')
