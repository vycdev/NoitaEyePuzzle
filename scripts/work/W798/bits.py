"""Synthetic identifiability of each observed switch. Reads no Eye text."""
import ctypes as C
from itertools import product, permutations
from collections import Counter
import time
from common import (TMP,Model,TIERS,menu,books,rng,save,ptr,integer,test,Cap)
from practice import encoder, draw, safe

lib=C.CDLL(str(TMP/'bits.dylib'))
lib.possible.argtypes=[ptr,ptr,ptr,integer,integer,integer,integer,integer]
lib.possible.restype=C.c_bool

def allowed(spec,x,y,e,c,on):
    return lib.possible(spec,x,y,len(x),len(y),e,c,on)

def toy():
    outcomes=Counter()
    rand=rng('force-toy')
    for i in range(72):
        n=6+i%2
        perm=lambda:bytes(rand.sample(range(n),n))
        q=perm()
        m=Model(perm(),perm(),q[:3],q[3:6])
        x,y=(bytes(rand.choices(range(3),k=k)) for k in (6,5))
        truth={}
        for R in permutations(range(n),3):
            if any(m.s[r] in R for r in R):continue
            for on in product((False,True),repeat=3):
                if any(on[c] and not safe(m,R,c) for c in range(3)):continue
                emit=encoder(m,R,on)
                truth.setdefault((emit(x),emit(y)),set()).update(enumerate(on))
        for w,options in truth.items():
            spec=m.pack(w)
            for c in sorted(set(x+y)):
                for value in (0,1):
                    ok=(c,value) in options
                    for e in (0,1):
                        assert allowed(spec,x,y,e,c,value)==ok
                    outcomes['possible' if ok else 'impossible']+=1
    assert min(outcomes.values())>0 and len(outcomes)==2
    return outcomes

def run():
    data=dict(tiny=toy(),cpu=[0.,0.],summary={},completed=False)
    print('toy',data['tiny'],flush=True)
    for a,(book,starts,_) in books().items():
        totals=[Counter() for _ in TIERS]
        for name,m in menu(a).items():
            for rep in range(8):
                rand=rng(f'force/{a}/{name}/{rep}')
                i,j=rand.choice(starts),rand.choice(starts)
                x,y=book[i:i+64],book[j:j+64]
                readers,on=draw(m,rand)
                true=encoder(m,readers,on)
                left,right=true(x),true(y)
                spec=m.pack((left,right))
                direct={}
                for c in sorted(set(x+y)):
                    if on[c] or safe(m,readers,c):
                        flip=list(on)
                        flip[c]=not flip[c]
                        emit=encoder(m,readers,flip)
                        direct[c]=(emit(x),emit(y))
                previous=set()
                for z,(u,v) in enumerate(TIERS):
                    tally=totals[z]
                    tally['pairs']+=1
                    seen=sorted(set(x[:u]+y[:v]))
                    for e in range(2):
                        tic=time.process_time()
                        assert test(spec,x[:u],y[:v],e)
                        forced={c for c in seen if not allowed(spec,x[:u],y[:v],e,c,not on[c])}
                        data['cpu'][e]+=time.process_time()-tic
                        if data['cpu'][e]>50: raise Cap('CPU')
                        if e: assert forced==first
                        else: first=forced
                    assert previous<=forced
                    previous=forced
                    tally['all']+=int(len(forced)==len(seen))
                    tally['none']+=int(not forced)
                    for c in seen:
                        value='on' if on[c] else 'off'
                        same=(c in direct and direct[c][0][:u]==left[:u] and direct[c][1][:v]==right[:v])
                        assert not (same and c in forced)
                        tally[value]+=1
                        tally['fixed_'+value]+=int(c in forced)
                        tally['single_'+value]+=int(same)
        data['summary'][a]=totals
        print(a,totals,data['cpu'],flush=True)
    data['completed']=True
    save('identification.json',data)

if __name__=='__main__':
    run()
