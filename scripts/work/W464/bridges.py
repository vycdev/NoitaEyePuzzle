"""Conditional bridge census. Compress equivalent alignment paths."""
from collections import Counter, defaultdict
from itertools import permutations, product
from time import monotonic
import json
from screen import readbook, BOOKS, OUT, eyes

def alignments(n):
    # Generate source provenance by edits on a row of source indices.
    for size in range(n-2,n+3):
        states={tuple(range(size))}
        for cost in range(3):
            width=size
            nxt=set()
            for row in states:
                width=len(row)
                if width==n: yield size,cost,row
                if cost==2: continue
                if abs(width-1-n)<=1-cost:
                    nxt.update(row[:i]+row[i+1:] for i in range(width) if row[i]>=0)
                if abs(width+1-n)<=1-cost:
                    nxt.update(row[:i]+(-1,)+row[i:] for i in range(width+1))
            states=nxt

def grouped(edges,paths):
    rows=set()
    for size,cost,path in paths:
        projected=tuple((path[i],path[j]) for i,j in edges if path[i]>=0 and path[j]>=0)
        rows.add((size,cost,projected))
    return sorted(rows)

def intervals(s,menus):
    # Byte bitsets. Primitive equality by direct comparison at a given lag.
    cache={}
    masks={size:int.from_bytes(b'\x01'*(len(s)-size+1),'little') for size in range(44,49)}
    for rows in menus:
        found={}
        for size,cost,edges in rows:
            ok=masks[size]
            one=two=ok
            for i,j in edges:
                if (i,j) not in cache:
                    cache[i,j]=int.from_bytes(bytes(a==b for a,b in zip(s[i:],s[j:])),'little')
                m=cache[i,j]
                if not cost: two=one|(two&m)
                if cost<=1: one=ok|(one&m)
                ok&=m
                if cost==2 and not ok: break
            for d,valid in enumerate((ok,one,two)[:3-cost],cost):
                while valid:
                    lo=valid&-valid
                    k=(size,(lo.bit_length()-1)//8)
                    found[k]=min(d,found.get(k,3))
                    valid-=lo
        yield found

def run():
    start=monotonic()
    e=eyes()[0][0]
    edges=[(e.index(c),i) for i,c in enumerate(e) if e.index(c)<i]
    same=[(i,j) for i,j in edges if (i<28)==(j<28)]
    crossing=[(i,j) for i,j in edges if i<28<=j]
    l,r=zip(*crossing)
    bridges=[list(zip(p,r)) for p in permutations(l) if all(j-i>1 for i,j in zip(p,r))]
    assert bridges[0]==crossing
    paths=list(alignments(46))
    menus=[grouped(same+b,paths) for b in bridges]
    result=[dict(bridges=b,profiles=len(rows),hits={},split={}) for b,rows in zip(bridges,menus)]
    reference=json.loads((OUT/'distance.json').read_text())
    for lang in BOOKS:
        left,right=[[],[]],[[],[]]
        for ri,(s,cuts,_) in enumerate(readbook(lang),1):
            for i in range(len(s)-45):
                h=cuts[i+28]
                if all(s[i+a]==s[i+b] for a,b in same if b<28):
                    left[h].append(tuple(s[i+j] for j in l))
                if all(s[i+a]==s[i+b] for a,b in same if a>=28):
                    right[h].append(tuple(s[i+j] for j in r))
            for rec,found in zip(result,intervals(s,menus)):
                rec['hits'].setdefault(lang,[]).extend((ri,i,n,d) for (n,i),d in sorted(found.items()))
        target={(ri,i,n,d) for ri,i,n,_,_,d,_ in reference['books'][lang]['levhits']}
        assert set(result[0]['hits'][lang])==target
        for row in result:
            order=[l.index(a) for a,b in row['bridges']]
            row['split'][lang]=sum(x==y for h in range(2) for x,y in product(
                [tuple(z[j] for j in order) for z in left[h]],right[h]))
        assert result[0]['split'][lang]==len(reference['books'][lang]['solutions'])
        print(lang,monotonic()-start,flush=True)
    for row in result:
        counts=Counter(d for hits in row['hits'].values() for _,_,_,d in hits)
        best=min(counts,default=3)
        row['score']=[-best,counts[best]]
    ge=sum(r['score']>=result[0]['score'] for r in result)
    print(ge,len(result),[r['score'] for r in result])
    (OUT/'bridges.json').write_text(json.dumps(dict(paths=len(paths),inclusive=ge,
        menu=result,seconds=monotonic()-start),indent=1)+'\n')
if __name__=='__main__': run()
