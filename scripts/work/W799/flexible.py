"""Follow-up 5. Vary three cuts on all templates with a clean central 28."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from ctypes import CDLL,c_int,c_char_p,POINTER,create_string_buffer
from functools import lru_cache
from itertools import product,combinations
import time
from base import CELLS,L,TMP,WIDTH,START,CUTS,model,w780_function,alignment,save
from placement import PAIRS,bounds,candidates
from short import make,variant,ARMS

kernel=w780_function('audit.py','kernel')
minimum=w780_function('local.py','minimum')
tester=w780_function('local.py','tester',lru_cache=lru_cache,kernel=kernel,minimum=minimum,combinations=combinations)
lib=CDLL(str(TMP/'flex.so'))
ptr=POINTER(c_int)
lib.pairs.argtypes=[c_char_p,c_char_p,c_int,c_int,ptr,c_int,ptr,c_int,c_char_p]
lib.pairs.restype=None
lib.merge3.argtypes=[c_char_p,c_char_p,c_char_p,c_int,c_int,c_int,ptr]
lib.merge3.restype=None
CHOICES=[[-1]+[t for t in range(s,s+w) if t<15 or t>42] for s,w in zip(START,WIDTH)]
SIZES=[len(c) for c in CHOICES]
ARGS=[(c_int*n)(*c) for n,c in zip(SIZES,CHOICES)]
INDICES=[c.index(t) for c,t in zip(CHOICES,CUTS)]


def direct_pair(x,y,lo,hi,i,j):
    # W780 tester reports 1 for bijective but forced, so independently
    # require the unequal cut here too.
    test=tester(x,y,lo,hi-1)
    def one(a,b):
        if a==b!=-1:
            return 0
        cuts=tuple(sorted(t for t in (a,b) if lo<=t<hi))
        first=lo
        for t in cuts:
            if (x[t],y[t]) in zip(x[first:t],y[first:t]):
                return 0
            first=t+1
        return test(cuts)
    return bytes(one(a,b) for a,b in product(CHOICES[i],CHOICES[j]))


def pair(rows,i,j,a,b,check):
    p,c=a
    q,d=b
    x=bytes(rows[p][c:c+51])
    y=bytes(rows[q][d:d+51])
    lo,hi=bounds(i,j)
    buf=create_string_buffer(SIZES[i]*SIZES[j])
    lib.pairs(x,y,lo,hi,ARGS[i],SIZES[i],ARGS[j],SIZES[j],buf)
    if check:
        assert buf.raw==direct_pair(x,y,lo,hi,i,j)
    return buf.raw


def evaluate(rows,check=False):
    memo={}
    for loc in candidates(rows):
        tabs=[]
        for i,j in PAIRS:
            key=i,j,loc[i],loc[j]
            if key not in memo:
                memo[key]=pair(rows,*key,check)
            tabs.append(memo[key])
        counts=(c_int*8)()
        lib.merge3(*tabs,*SIZES,counts)
        def grade(idx):
            return min(tab[idx[i]*SIZES[j]+idx[j]] for tab,(i,j) in zip(tabs,PAIRS))
        if check:
            other=[0]*8
            for ix in product(*map(range,SIZES)):
                n=sum(v!=0 for v in ix)
                for g in range(grade(ix)):
                    other[n+4*g]+=1
            assert list(counts)==other
        yield loc,counts[:4],counts[4:],grade(INDICES)


def batch(cell):
    lang,act=cell
    start=time.monotonic()
    stats={arm:Counter() for arm in ARMS}
    for i in range(1000):
        tx,org,p,t,key=make(lang,act,i,'short')
        for arm in ARMS:
            text=variant(tx,org,p,t,arm,lang,act,i,'short')
            ct=model.encode(text,key)
            result=list(evaluate(ct,check=i==0))
            if arm in ('clean','edited'):
                match=[r for r in result if r[0]==tuple(org.items())]
                assert len(match)==1 and (match[0][3]==2 if arm=='edited' else match[0][2][0])
            stat=stats[arm]
            stat['packets']+=1
            stat['locations']+=len(result)
            for k,tag in [(1,'runs'),(2,'swap')]:
                passes=[r for r in result if any(r[k])]
                stat[tag+'_fixed']+=any(r[3]>=k for r in result)
                stat[tag+'_pass']+=bool(passes)
                stat[tag+'_le2']+=any(any(r[k][:3]) for r in passes)
                stat[tag+'_unique_loc']+=len(passes)==1
                stat[tag+'_unique_alignment']+=len({alignment(dict(r[0])) for r in passes})==1
                stat[tag+'_only_truth']+=len(passes)==1 and passes[0][0]==tuple(org.items())
        if i==49:
            print(cell,'50',round(time.monotonic()-start,3),flush=True)
    print(cell,'finished',round(time.monotonic()-start,3),flush=True)
    return lang+str(act),dict(seconds=round(time.monotonic()-start,3),arms=stats)


if __name__=='__main__':
    begin=time.monotonic()
    with ProcessPoolExecutor(max_workers=2) as pool:
        stats=dict(pool.map(batch,CELLS))
    results=list(evaluate(L.EYES,True))
    eye=[]
    for k in (1,2):
        passed=[r for r in results if any(r[k])]
        per_alignment={}
        for loc,*_ in passed:
            key=alignment(dict(loc))
            matches=[r for r in passed if alignment(dict(r[0]))==key]
            per_alignment[key]=dict(placements=len(matches),counts=[sum(r[k][i] for r in matches) for i in range(4)])
        eye.append(sorted(per_alignment.items()))
    print('eye',eye)
    menu=Counter(sum(v>=0 for v in pattern) for pattern in product(*CHOICES)
                 if len({v for v in pattern if v>=0})==sum(v>=0 for v in pattern))
    save('flexible',dict(menu=menu,seconds=round(time.monotonic()-begin,3),eye=eye,placements=results,cells=stats))
