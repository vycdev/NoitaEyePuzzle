"""Public inputs, interval decisions and literal witness replay for W800."""
from pathlib import Path
import ctypes as C
import functools
import itertools as it
import json
import random
import sys
import time
from collections import Counter

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'W783'))
import core as w
import positions

OUT = Path('results/work/W800')
TMP = Path('generated/work_W800')
CELLS = list(it.product(w.STOPS,(1,3),(0,1)))
ROUTES = ('reverse','forward')
assert w.STATES == [1465118639,278659395,1914101305]
assert len(w.SPANS)==15

def rng(*key):
    return random.Random('800/'+'/'.join(map(str,key)))

def dump(name,obj):
    data = (json.dumps(obj,separators=(',',':'))+'\n').encode()
    assert len(data)<2**20
    (OUT/name).write_bytes(data)

def body(rows,frame):
    return [g[frame:] for g in rows]

def links(frame):
    return [(p,a-frame,q,b-frame,n) for p,a,q,b,n in w.SPANS]

def bar(B,frame):
    return w.s.first_prev(B,frame)

def controls(rows):
    for i in range(8):
        perm = rng('labels',i).sample(range(83),83)
        yield 'labels'+str(i),[[g[0]]+[perm[x] for x in g[1:]] for g in rows],w.DECKS
    for i in range(8):
        perm = rng('heads',i).sample(range(74),74)+list(range(74,83))
        decks = {k:[B[j] for j in perm] for k,B in w.DECKS.items()}
        assert all(B[74:]==w.DECKS[k][74:] for k,B in decks.items())
        yield 'heads'+str(i),rows,decks

@functools.lru_cache(None)
def lib(route):
    assert route in ROUTES+('events',)
    x=C.CDLL(str(TMP/(route+'.dylib')))
    if route=='reverse':
        x.init.argtypes=[C.c_char_p,C.c_int,C.c_int]
        assert x.init(w.flat(w.SPANS),15,48)>0
    x.search.argtypes=[C.c_int]+[C.c_char_p]*3+[C.c_int]*9+[C.c_double,C.c_void_p,C.c_void_p]
    return x

def solve(route,rows,ranges,stop,inv,blocked,limit=16,lo=2,alpha=83,stride=None,
          budget=60.,count=False,fixed=None,blocks=False):
    if blocks:assert route!='reverse'
    if stride is None:
        stride=alpha-1
    h=max(map(len,rows))
    assert 1<=lo<=limit<=160 and h<=160 and 0<=inv<=1 and alpha-1<=stride<=alpha
    assert 0<=stop<=(4178 if route=='reverse' else 525000) and 0<=blocked<=alpha and len(rows)<=9 and len(ranges)<=32
    if count:
        assert paths(h,limit,lo)<2**128
    witness=C.create_string_buffer(h)
    if fixed is not None:
        check_path(fixed,h,limit,lo)
        witness.raw=bytes(fixed)
    stats=(C.c_uint64*8)()
    method=lib(route)
    tic=time.process_time()
    status=method.search(len(rows),bytes(map(len,rows)),w.flat(rows),w.flat(ranges),len(ranges),
                         alpha,stop,inv,limit,blocked,lo,-stride if blocks else stride,2 if fixed is not None else int(not count),
                         budget,witness,stats)
    dt=time.process_time()-tic
    assert status in (-1,0,1)
    z=stats[0]+(stats[1]<<64) if status>=0 else None
    data=dict(status=status,ways=z,cpu=dt,nodes=stats[2],trials=stats[3],bar_cuts=stats[4],
              map_cuts=stats[5],cache_hits=stats[6],comparisons=stats[7])
    if status==1:
        ans=list(witness.raw)
        check_path(ans,h,limit,lo)
        if fixed is not None:assert ans==list(fixed)
        return data,ans
    return data,None

def check_path(schedule,h,limit=16,lo=2):
    assert len(schedule)==h and schedule[0]==0
    s=0
    for i,k in enumerate(schedule):
        if k!=s:
            assert k==i and lo<=i-s<=limit
            s=k
    assert 1<=h-s<=limit

@functools.lru_cache(None)
def paths(h,limit=16,lo=2):
    return int(1<=h<=limit)+sum(paths(h-i,limit,lo) for i in range(lo,min(limit+1,h)))

def uneven(h,r,lo=2,limit=16):
    out=[]
    while len(out)<h:
        step=r.randint(lo,limit)
        out.extend([len(out)]*step)
    return out[:h],len(out)-h

@functools.lru_cache(256)
def masks(stop,inv,h,stride=82):
    if stride==82 and stop in w.STOPS:
        return list(w.mask_rows(stop,0,83,inv,h))
    return generic(stop,inv,h,83,stride)

def generic(stop,inv,h,n,stride):
    st=234899046*pow(16807,stop,2147483647)%2147483647
    out=[]
    for _ in range(h):
        q=list(range(n))
        for i in range(n-1,n-1-stride,-1):
            st=st*16807%2147483647
            j=(i*st+1073741823)//2147483647
            q[i],q[j]=q[j],q[i]
        out.append([q.index(y) for y in range(n)] if inv else q)
    return out

def failures(z,blocked):
    return [(p,i) for p,row in enumerate(z) for i,x in enumerate(row)
            if x==(row[i-1] if i else blocked)]

def review(z,ranges,schedule,blocked):
    # field 0: side(s) cut inside stretch, bit 1 left, bit 2 right.
    # fields 1..4 and 5..8 count pairs by the same bits at the two
    # compared columns, separately for left-only and right-only repeats.
    rows=[]
    first=None
    for k,(p,a,q,b,n) in enumerate(ranges,1):
        def split(i,j):
            return (schedule[a+i]!=schedule[a+j])+2*(schedule[b+i]!=schedule[b+j])
        rec=[split(0,n-1)]+[0]*8
        for j in range(1,n):
            for i in range(j):
                L=z[p][a+i]==z[p][a+j]
                R=z[q][b+i]==z[q][b+j]
                if L!=R:
                    cuts=split(i,j)
                    rec[1+4*R+cuts]+=1
                    if first is None:first=[k,i,j,1+R,cuts]
        rows.append(rec)
    bad=failures(z,blocked)
    return dict(first_bar=bad[0] if bad else None,bars=len(bad),first_map=first,
                cut=sum(bool(x[0]) for x in rows),failed=sum(any(x[1:]) for x in rows),spans=rows)

def replay(rows,decks,cell,schedule,expect=None,limit=16,lo=2,stride=82,ranges=None,blocks=False):
    stop,frame,inv=cell
    B=decks[stop]
    g=body(rows,frame)
    check_path(schedule,max(map(len,g)),limit,lo)
    if ranges is None:ranges=links(frame)
    full=masks(stop,inv,len(schedule),stride)
    ids={s:k for k,s in enumerate(sorted(set(schedule)))}
    selected=[full[ids[s] if blocks else s] for s in schedule]
    z=w.undo(B,frame,g,83,selected)
    if expect is not None:assert z==expect
    wire=w.print_cards(B,frame,z,83,selected)
    assert [r[:frame]+t for r,t in zip(rows,wire)]==rows
    check=review(z,ranges,schedule,bar(B,frame))
    counts=w.conflicts(z,0,ranges)
    assert counts==[n for x in check['spans'] for n in (sum(x[1:5]),sum(x[5:]))]
    assert positions.valid(positions.pairs(z,ranges),set())==(check['failed']==0)
    # Independent first-occurrence codes and physical reverse lookup.
    for p,a,q,b,n in ranges:
        x=z[p][a:a+n];y=z[q][b:b+n]
        assert all(selected[a+i][v]==g[p][a+i] for i,v in enumerate(x))
        assert ([x.index(v) for v in x]==[y.index(v) for v in y])==(
            len(set(x))==len(set(y))==len(set(zip(x,y))))
    return check

def run_one(route,rows,decks,cell,budget,**kw):
    stop,frame,inv=cell
    spans=kw.pop('ranges',links(frame))
    m,ans=solve(route,body(rows,frame),spans,stop,inv,bar(decks[stop],frame),budget=budget,**kw)
    if ans:
        d=replay(rows,decks,cell,ans,ranges=spans,**{k:v for k,v in kw.items() if k in ('lo','limit','stride','blocks')})
        assert d['bars']==d['failed']==0
        m['cut']=d['cut']
        m['cut_mask']=[x[0] for x in d['spans']]
    return m
