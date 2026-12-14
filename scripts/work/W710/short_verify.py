"""Independent short join. Python integer bitsets over tape IDs and book offsets.
Rebuild all pairs of marginal domains by explicit W692 forward steps.
"""
from functools import lru_cache
from collections import Counter
from common import C,GEN,OUT,P,S,I,bind,BOOKS,book,panels,decks,indep,time,write,json
from collections import deque

def split_mask(x):
    while x:
        v=x&-x
        yield v.bit_length()-1
        x^=v

def project(deck,prev,w):
    bank=[]
    for b in range(83):
        for d in range(1,83):
            tape=deque()
            head=b
            for _ in range(83):
                tape.append(deck[head])
                head=(head+d)%83
            bank.append(tape)
    @lru_cache(None)
    def domain(visits):
        times=list(split_mask(visits))
        bits=0
        for i,tape in enumerate(bank):
            t=times[0]
            before=w[t-1] if t else prev
            if tape[0] not in (before,w[t]): continue
            q=tape.copy()
            for t in times:
                card,_=indep.emit(q,w[t-1] if t else prev)
                if card!=w[t]: break
            else:
                bits|=1<<i
        return bits
    return domain

def pattern(word):
    visits={}
    for j,c in enumerate(word):
        visits[c]=visits.get(c,0)|(1<<j)
    return visits

@lru_cache(None)
def slots(d):
    flags=0
    while d:
        b=((d&-d).bit_length()-1)//82
        flags|=1<<b
        d&=~(((1<<82)-1)<<(82*b))
    return flags

def distinct(options):
    # Eliminate every forced value. The remaining 2-choice lists
    # are tested by branching on an arbitrary one, with no witness output.
    if not options: return True
    m=min(options,key=lambda x:bool(x&(x-1)))
    options.remove(m)
    for b in split_mask(m):
        reduced=[x&~(1<<b) for x in options]
        if all(reduced) and distinct(reduced): return True
    return False

def verify(text,k,starts,ends,left,right,on_pair=None):
    width=(len(ends)+7)//8
    groups=[{} for _ in range(30)]
    for i,j in enumerate(ends):
        for c,p in pattern(text[j:j+k]).items():
            if p not in groups[c]: groups[c][p]=bytearray(width)
            groups[c][p][i//8]|=1<<(i%8)
    for c in range(30):
        groups[c]={p:int.from_bytes(bits,'little') for p,bits in groups[c].items()}
    universe=(1<<len(ends))-1
    @lru_cache(None)
    def allowed(c,p):
        m=universe
        for q,bits in groups[c].items():
            if not (left(p)&right(q)): m^=bits
        return m
    tested=accepted=0
    for i in starts:
        a=pattern(text[i:i+k])
        m=universe
        for c,p in a.items():
            m&=allowed(c,p)
            if not m: break
        for j in split_mask(m):
            tested+=1
            if tested>2000000: raise RuntimeError('pair cap')
            u={c:left(p) for c,p in a.items()}
            for c,q in pattern(text[ends[j]:ends[j]+k]).items():
                u[c]=right(q) if c not in u else u[c]&right(q)
            if distinct([slots(x) for x in u.values()]):
                accepted+=1
                if on_pair: on_pair(i,ends[j])
    allowed.cache_clear()
    return dict(k=k,left=len(starts),right=len(ends),tried=tested,count=accepted)

def main():
    tic=time.monotonic()
    mark=bind(C.CDLL(str(GEN/'local_marks.dylib')),'mark',[S,S,I,S,I,P])
    # Check each reported maximum and the very next length. By monotonicity
    # this covers all longer prefixes.
    results={}
    primary=json.loads((OUT/'primary.json').read_text())
    short=json.loads((OUT/'short.json').read_text())
    for lang in BOOKS:
        text,_=book(lang)
        for tag,d in decks().items():
            for f,(w,z) in panels()[0].items():
                name=f'{lang}-{tag}-c{f}'
                prev=-1 if f==1 else 5
                t0=time.monotonic()
                bound=short['eye'][name]['depth']
                stages=[]
                marks=[]
                for h,wire in enumerate((w,z)):
                    b=(C.c_ubyte*(len(text)-63))()
                    mark(d,wire,prev,text,len(b),b)
                    a=primary['eye'][name]['local'][h]
                    counts=Counter(bytes(b))
                    assert [counts[i] for i in range(32)]==[x+y for x,y in zip(a['domain'],a['matching'])]
                    marks.append(bytes(b))
                left,right=project(d,prev,w),project(d,prev,z)
                for k in (bound+1,bound):
                    starts,ends=([i for i,n in enumerate(m) if n>=k] for m in marks)
                    stages.append(verify(text,k,starts,ends,left,right))
                left.cache_clear()
                right.cache_clear()
                assert stages[0]['count']==0 and stages[1]['count']==short['eye'][name]['count']>0
                assert sum(r['tried'] for r in stages)<=2000000
                results[name]=dict(rows=stages,seconds=time.monotonic()-t0)
                print(name,results[name],flush=True)
    write('short_replay.json',dict(eye=results,seconds=time.monotonic()-tic))

if __name__=='__main__':
    main()
