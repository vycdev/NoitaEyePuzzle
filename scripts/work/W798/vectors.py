"""Follow-up 5 extension, practice only."""
from common import (TMP,OUT,books,menu,ptr,integer,TIERS,save,rng,Model,Cap)
from practice import encoder, draw, safe
from collections import Counter
import ctypes as C
from statistics import median
import itertools as it
import time
import json

lib=C.CDLL(str(TMP/'vectors.dylib'))
lib.vectors.argtypes=[ptr,ptr,ptr,integer,integer,ptr,integer,C.POINTER(C.c_longlong)]
lib.vectors.restype=None
cpu=[0.,0.]

def count(spec,x,y,r):
    out=(C.c_longlong*4)()
    for e in [0,1]:
        t=time.process_time()
        lib.vectors(spec,x,y,len(x),len(y),bytes(r),e,out)
        cpu[e]+=time.process_time()-t
        if cpu[e]>45: raise Cap('CPU')
        if not e: first=tuple(out)
        else: assert first==tuple(out)
    return first

def cube(m,r,on,x,y,u,v):
    # At any differing update, neither exchanged card is still needed.
    # Induction on each future observed trajectory works for every subset.
    free={c for c in x+y if safe(m,r,c)}
    for t,w in [(x,u),(y,v)]:
        d=m.b
        later=Counter(w)
        for a,g in zip(t,w):
            assert d[r[a]]==g
            later[g]-=1
            d=[d[i] for i in m.s]
            p,q=m.x[a],m.y[a]
            if later[d[p]] or later[d[q]]: free.discard(a)
            if on[a]: d[p],d[q]=d[q],d[p]
    alt=[bool(z)^(c in free) for c,z in enumerate(on)]
    emit=encoder(m,r,alt)
    assert emit(x)==u and emit(y)==v
    return 1<<len(free)

def controls():
    checked=0
    rand=rng('vector-toy')
    for i in range(100):
        n=6+i%2
        perm=lambda:bytes(rand.sample(range(n),n))
        q=perm()
        m=Model(perm(),perm(),q[:3],q[3:6])
        x,y=(bytes(rand.choices(range(2+i%2),k=k)) for k in (6,4))
        truth={}
        mask=sum(1<<c for c in set(x+y))
        for r in it.permutations(range(n),3):
            if any(m.s[j] in r for j in r):continue
            for on in it.product([0,1],repeat=3):
                if any(z and not safe(m,r,c) for c,z in enumerate(on)): continue
                emit=encoder(m,r,on)
                key=emit(x),emit(y)
                bits=sum(z<<c for c,z in enumerate(on))&mask
                truth.setdefault(key,{}).setdefault(r,set()).add(bits)
        for w,by_bank in truth.items():
            r=next(iter(by_bank))
            all_bits=set().union(*by_bank.values())
            maybe=0
            must=mask
            for b in all_bits:
                maybe|=b
                must&=b
            assert count(m.pack(w),x,y,r)==(len(all_bits),len(by_bank[r]),maybe,must)
            checked+=1
    return checked

def run():
    ident=json.loads((OUT/'identification.json').read_text())
    res=dict(tiny=controls(),cpu=cpu,completed=False)
    print(res,flush=True)
    records=[[] for _ in TIERS]
    for a,(book,starts,_) in books().items():
        totals=[Counter() for _ in TIERS]
        for name,m in menu(a).items():
            for rep in range(8):
                rand=rng(f'force/{a}/{name}/{rep}')
                i,j=rand.choice(starts),rand.choice(starts)
                x,y=book[i:i+64],book[j:j+64]
                R,on=draw(m,rand)
                emit=encoder(m,R,on)
                u,v=emit(x),emit(y)
                for tier,(s,t) in enumerate(TIERS):
                    all_masks,fixed,possible,required=count(m.pack((u,v)),x[:s],y[:t],R)
                    lower=cube(m,R,on,x[:s],y[:t],u[:s],v[:t])
                    assert lower<=fixed<=all_masks
                    totals[tier]['all']+=int(all_masks==1)
                    for c in set(x[:s]+y[:t]):
                        assert not ((required>>c&1) and not on[c])
                        assert not (on[c] and not (possible>>c&1))
                        totals[tier]['fixed_on']+=(required>>c)&1
                        totals[tier]['fixed_off']+=1-((possible>>c)&1)
                    records[tier].append([all_masks,fixed,lower])
        for z,h in enumerate(totals):
            for k,n in h.items():
                assert n==ident['summary'][str(a)][z][k]
        print('checked',a,cpu,flush=True)
    res['stats']=[]
    for group in records:
        res['stats'].append(dict(medians=list(map(median,zip(*group))),
              maxima=list(map(max,zip(*group))),
              unique=[sum(v==1 for v in column) for column in zip(*group)],
              same_bank_count=sum(p==q for p,q,h in group),
              cube_exact=sum(q==h for p,q,h in group)))
    res['completed']=True
    res['counts']=records
    print(res['stats'])
    save('vectors.json',res)

if __name__=='__main__': run()
