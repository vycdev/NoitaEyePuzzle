"""Full scan, plus W780 direct extension and an independent Cartesian join."""
from collections import defaultdict, Counter
from ctypes import CDLL, c_int, c_char_p, POINTER
from itertools import combinations, groupby, product
from operator import itemgetter
from base import TMP,extend

scan=CDLL(str(TMP/'scan.so')).scan
scan.argtypes=[c_char_p,POINTER(c_int),POINTER(c_int),c_int,c_int]
scan.restype=c_int
buf=(c_int*(5*4096))()
NIL=(0,0,0,0,0)
PAIRS=list(combinations(range(9),2))
TRIPLES=list(combinations(range(9),3))


def enumerate_intervals(rows,check=False):
    lengths=(c_int*9)(*map(len,rows))
    raw=b''.join(b'\0'+bytes(row[1:]) for row in rows)
    n=scan(raw,lengths,buf,len(buf)//5,check)
    assert n>=0
    hits=[tuple(buf[i:i+5]) for i in range(0,n*5,5)]
    if check:
        expected=[(p,q,d,a,b) for p,q in PAIRS
                  for d in range(22-len(rows[p]),len(rows[q])-21) if d
                  for a,b in extend(rows,p,q,d)]
        assert expected==hits,(expected,hits)
    return hits


def conflicts(x,y):
    # Number of equal pairs on either side minus twice the shared ones.
    def pairs(v):
        return sum(n*(n-1)//2 for n in Counter(v).values())
    return pairs(x)+pairs(y)-2*pairs(zip(x,y))


def groups(rows,hits):
    edges=defaultdict(list)
    for (p,q,d),items in groupby(hits,itemgetter(0,1,2)):
        current=[]
        for _,_,_,a,b in items:
            if current and current[-1][1]<=a:
                edges[p,q].append((d,current))
                current=[]
            current.append((a,b))
        edges[p,q].append((d,current))
    result={}
    for (p,q),entries in edges.items():
        by_offset=defaultdict(list)
        for d,windows in entries:
            i,j=windows[0][0],windows[-1][1]
            f=conflicts(rows[p][i:j],rows[q][i+d:j+d]) if len(windows)>1 else 0
            by_offset[d].append((i,j,len(windows),f))
        result[p,q]=by_offset
    return result


def joins(g):
    out={}
    for p,q,r in TRIPLES:
        if (p,q) not in g or (p,r) not in g or (q,r) not in g:
            continue
        qr=g[q,r]
        for a,x in g[p,q].items():
            for b,y in g[p,r].items():
                if b-a not in qr:
                    continue
                for u,v,w in product(x,y,qr[b-a]):
                    lo=max(u[0],v[0],w[0]-a)
                    hi=min(u[1],v[1],w[1]-a)
                    if hi<=lo:
                        continue
                    score=(*sorted((u[2],v[2],w[2])),hi-lo,u[3]+v[3]+w[3])
                    key=(p,q,r,a,b,u[0],v[0],w[0])
                    out[key]=(score,(lo,hi),u,v,w)
    return out


def independent(rows,hits,fast_groups,fast):
    # Connected components by all pairwise intersections of column sets.
    # Join from the r end, using explicit sets on all three clocks.
    edges=defaultdict(list)
    for (p,q,d),items in groupby(hits,itemgetter(0,1,2)):
        components=[]
        for _,_,_,a,b in items:
            span=set(range(a,b))
            count=1
            keep=[]
            for old,n in components:
                if old.intersection(span):
                    count+=n
                    span.update(old)
                else:
                    keep.append((old,n))
            components=keep+[(span,count)]
        for src,n in components:
            dst={i+d for i in src}
            cost=sum((rows[p][i]==rows[p][j])!=(rows[q][i+d]==rows[q][j+d])
                     for i,j in combinations(src,2))
            group=(min(src),max(src)+1,n,cost)
            assert group in fast_groups[p,q][d]
            edges[p,q].append((src,dst,d,group))
    assert sum(map(len,edges.values()))==sum(len(v) for e in fast_groups.values() for v in e.values())
    slow={}
    for p,q,r in TRIPLES:
        for (q0,r0,c,w),(p1,r1,b,v),(p2,q2,a,u) in product(edges[q,r],edges[p,r],edges[p,q]):
            if c+a!=b:
                continue
            common=sorted(i for i in p1 & p2 if i+a in q0 & q2 and i+b in r0 & r1)
            if common:
                value=tuple(sorted(t[-2] for t in (w,v,u)))+(len(common),sum(t[-1] for t in (w,v,u)))
                slow[p,q,r,a,b,u[0],v[0],w[0]]=(value,(common[0],common[-1]+1),u,v,w)
    assert fast==slow


def detect(rows,check=False):
    hits=enumerate_intervals(rows,check)
    g=groups(rows,hits)
    j=joins(g)
    if check:
        independent(rows,hits,g,j)
    return hits,g,j


def summary(j,target):
    scores={}
    for k,v in j.items():
        scores[k[:5]]=max(scores.get(k[:5],NIL),v[0])
    peak=max(scores.values(),default=NIL)
    best=sorted(k for k,v in scores.items() if v==peak)
    rank=1+sum(v>scores[target] for v in scores.values()) if target in scores else None
    return dict(score=peak,alignments=len(scores),joins=len(j),winner=best[0] if best else None,
                ties=len(best),planted_score=scores.get(target,NIL),rank=rank,
                selected=bool(best and best[0]==target),among=target in best,found=target in scores)
