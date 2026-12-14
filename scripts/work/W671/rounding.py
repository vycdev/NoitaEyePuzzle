"""Interval enumeration of the complete initial-state space and exact clipping.

The census used a NumPy sweep. This calculation uses no vector enumeration:
until only one state remains in a range, branch on successive modular quotients.
"""
from fractions import Fraction as F
import json
import struct
import time
from count import A, S, P, INV, R, save, deal, required, native

TAIL=json.loads((R/'deck.json').read_text())['c0_by_id']
NEED=required(TAIL)


def search(bands):
    counts=[0]*len(bands)
    hits=[]

    def advance(lo,hi,n,m,c):
        # First drawn state x in [lo,hi]. State n has the form m*x-c.
        counts[n]+=hi-lo+1
        if n==len(bands)-1:
            hits.extend((x*INV)%P for x in range(lo,hi+1))
            return
        if lo==hi:
            s=m*lo-c
            for k in range(n+1,len(bands)):
                s=s*A%P
                if not bands[k][0]<=s<=bands[k][1]:
                    return
                counts[k]+=1
            hits.append(lo*INV%P)
            return
        low,high=bands[n+1]
        m*=A
        c*=A
        for quotient in range((m*lo-c)//P,(m*hi-c)//P+1):
            shift=c+quotient*P
            left=max(lo,(low+shift+m-1)//m)
            right=min(hi,(high+shift)//m)
            if left<=right:
                advance(left,right,n+1,m,shift)
    advance(*bands[0],0,1,0)
    return dict(counts=counts,hits=hits)


def f32(z):
    return struct.unpack('<f',struct.pack('<f',z))[0]


def lua(variant):
    def index(s,i):
        if variant=='nearest': return (s*i+P//2)//P
        if variant=='inclusive': return int((s*native.SCALE)*(i+1))
        v=f32(s*native.SCALE)*i
        return int(.5+(f32(v) if variant=='Randomf' else v))

    def threshold(i,j):
        lo,hi=1,P
        while lo<hi:
            mid=(lo+hi)//2
            if index(mid,i)<j: lo=mid+1
            else: hi=mid
        return lo
    bands=[(threshold(82-k,j),threshold(82-k,j+1)-1) for k,j in enumerate(NEED)]
    result=search(bands)
    deck,raw,posted=deal(S)
    same=0
    for s in result['hits']+[S]:
        states=deal(s)[1]
        d=list(range(83))
        moves=[]
        for i,z in zip(range(82,0,-1),states):
            j=index(z,i)
            moves.append(j)
            d[j],d[i]=d[i],d[j]
        if s in result['hits']: assert d[74:]==TAIL
        if s==S:
            result.update(posted_tail=d[74:],posted_deck_identical=d==deck,
                          index_differences=[k+1 for k in range(82) if moves[k]!=posted[k]])
    return result


# A polygon stores its closure in boundary order. The true polygon can have
# open edges. Never admit a final cell unless its relative interior satisfies
# ALL strict inequalities. This also handles segments or singleton vertices.
def clip(poly,line,high):
    sx,sy,c=line
    out=[]
    prev=poly[-1]
    old=prev[0]*sx+prev[1]*sy-c
    for p in poly:
        d=p[0]*sx+p[1]*sy-c
        if d*old<0:
            t=old/(old-d)
            out.append((prev[0]+t*(p[0]-prev[0]),prev[1]+t*(p[1]-prev[1])))
        if (d>=0 if high else d<=0):
            out.append(p)
        prev,old=p,d
    return list(dict.fromkeys(out))


def center(poly):
    return tuple(sum(axis,F(0))/len(poly) for axis in zip(*poly))


def area(poly):
    return abs(sum(x*t-y*z for (x,y),(z,t) in zip(poly,poly[1:]+poly[:1])))/2


def classify(s):
    posted,raw,_=deal(s)
    lines=[]
    floors=[]
    for i,x in zip(range(82,0,-1),raw):
        q,r=divmod(i*x,P)
        assert r
        floors.append(q)
        lines.append((x,P,P-r))
    def moves(a,b):
        return tuple(int((82-k+a)*v/P+b) for k,v in enumerate(raw))

    def replay(indices):
        d=list(range(83))
        for i,j in zip(range(82,0,-1),indices):
            d[i],d[j]=d[j],d[i]
        return tuple(d)
    zero,one=F(0),F(1)
    poly=[(zero,zero),(one,zero),(zero,one)]
    for k,j in enumerate(NEED):
        assert j in (floors[k],floors[k]+1)
        poly=clip(poly,lines[k],j>floors[k])
        if not poly: return {}
    if list(moves(*center(poly))[:9])!=NEED: return {}
    feasible=poly
    # Propagate closed faces, then test a rational interior point per leaf.
    cells=[(tuple(NEED),poly)]
    for k in range(9,82):
        split=[]
        for path,poly in cells:
            for high in (0,1):
                f=clip(poly,lines[k],high)
                if f: split.append((path+(floors[k]+high,),f))
        cells=split
    decks=set()
    sizes=[]
    for js,poly in cells:
        if moves(*center(poly))!=js: continue
        d=replay(js)
        assert list(d[74:])==TAIL and d not in decks
        decks.add(d)
        sizes.append(area(poly))
    assert sum(sizes)==area(feasible)
    # Independent one-dimensional enumeration, including every breakpoint.
    points={zero,one}
    for x,y,z in lines:
        t=F(2*z-y,2*x-y)
        if zero<t<one: points.add(t)
    pts=sorted(points)
    probes=sorted(points | {(a+b)/2 for a,b in zip(pts,pts[1:])})
    ok=[]
    line_decks=set()
    for k,t in enumerate(probes):
        d=replay(moves(t,(one-t)/2))
        if list(d[74:])==TAIL:
            ok.append(k)
            line_decks.add(d)
    assert line_decks<=decks
    if ok:
        assert ok==list(range(min(ok),max(ok)+1))
        ends=[min(ok),max(ok)]
        interval=[str(probes[ends[0]//2*2]),str(probes[(ends[1]+1)//2*2])]
        closed=[i%2==0 for i in ends]
    else:
        interval=closed=[]
    def invariants(ds):
        return [i for i in range(83) if len({d[i] for d in ds})==1]
    return dict(seed=s,feasible_closure=[[str(x),str(y)] for x,y in feasible],
                area_fraction=float(2*area(feasible)),deck_count=len(decks),
                zero_area_decks=sizes.count(0),invariant_slots=invariants(decks),
                min_agreement_with_nearest=min(sum(x==y for x,y in zip(posted,d)) for d in decks),
                segment_interval=interval,closed_ends=closed,
                segment_decks=len(line_decks),segment_invariants=invariants(line_decks))


def run():
    start=time.monotonic()
    report={k:lua(k) for k in ('nearest','inclusive','Random','Randomf')}
    assert report['nearest']['counts']==json.loads((R/'census.json').read_text())['rows']['012345678']['counts']
    # The envelope for fixed j is (j-1)*p < i*s < (j+1)*p.
    bands=[(max(1,(j-1)*P//i+1),min(P-1,((j+1)*P-1)//i))
           for i,j in zip(range(82,73,-1),NEED)]
    bound=search(bands)
    report.update(envelope=bound,feasible=[c for seed in bound['hits'] if (c:=classify(seed))])
    report.update(elapsed_s=time.monotonic()-start)
    save('rounding.json',report)
    print(report)


if __name__=='__main__': run()
