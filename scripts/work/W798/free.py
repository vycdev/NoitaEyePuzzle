"""Follow-up 2. Equality paths, allowing an arbitrary shared starting deck."""
import ctypes as C
from itertools import permutations, product
import json
import sys
import time
from common import (OUT,TMP,Model,menu,books,messages,packets,rng,save,remap,
                    ptr,integer,Cap,common)
from practice import encoder, draw, safe

lib=C.CDLL(str(TMP/'ties.dylib'))
lib.ties.argtypes=[ptr,ptr,ptr,ptr,C.POINTER(integer),C.POINTER(integer),
                   integer,integer,integer,C.c_void_p,C.c_double]
lib.ties.restype=integer

def test_links(m,u,text,ii,e,v=None,jj=None,cpu=1200):
    cnt=len(ii)
    out=C.create_string_buffer(cnt)
    assert bool(v)==bool(jj) and len(u)<=64
    done=lib.ties(m.pack((b'',b'')),u,v,text,ii,jj,cnt,len(u),e,out,cpu)
    if done<cnt: raise Cap('CPU')
    return out.raw

def vec(a):
    return (integer*len(a))(*a)

def toy():
    # Force both letters into one component. Equal emitted labels
    # require equal simulated cards, but different labels may coincide.
    rand=rng('ties-tiny')
    tally=[0,0]
    for n in (4,5,6):
        def perm(): return bytes(rand.sample(range(n),n))
        for step in range(600):
            q=perm()
            m=Model(perm(),perm(),q[:2],q[2:4])
            def window(a): return bytes(rand.choices(range(a),k=5))
            x,y=bytes([0,rand.randrange(2),1])+window(2)[3:],window(2)
            v=window(n) if step%2 else None
            u=bytes([0,rand.randrange(n),0])+window(n)[3:]
            if v: u=b'\0\1'+window(n)[2:]; y=y[:2]+b'\1'+y[3:]; v=v[:2]+b'\0'+v[3:]
            def exists():
                for R in permutations(range(n),2):
                    if not set(R).isdisjoint(m.s[j] for j in R): continue
                    for on in product((False,True),repeat=2):
                        if any(on[c] and not safe(m,R,c) for c in range(2)): continue
                        emit=encoder(m,R,on)
                        key={}
                        if all(key.setdefault(a,b)==b for a,b in
                               zip(u+(v or b''),emit(x)+(emit(y) if v else b''))):
                            return True
                return False
            ok=exists()
            tally[int(ok)]+=1
            for e in range(2):
                found=test_links(m,u,(x+y).ljust(69,b'\0'),vec([0]),e,v,vec([5]) if v else None)
                assert found[0]==ok,(m,x,y,u,v,ok,e)
    assert min(tally)>0
    return tally

def plants():
    n=0
    rand=rng('ties-plants')
    for a,(book,starts,_) in books().items():
        for m in menu(a).values():
            m=m._replace(b=bytes(rand.sample(range(83),83)))
            emit=encoder(m,*draw(m,rand))
            i,j=rand.sample(starts,2)
            u,v=emit(book[i:i+64]),emit(book[j:j+64])
            for e in range(2):
                assert test_links(m,u,book,vec([i]),e)==b'\1'
                assert test_links(m,u,book,vec([i]),e,v,vec([j]))==b'\1'
            n+=1
    return n

def equality(u,v):
    a={}
    return bytes(a.setdefault(c,len(a)) for c in u+v)

def prior():
    return [sum(json.loads((OUT/f).read_text())['cpu'][e]
                for f in ('summary.json','relaxed.json')) for e in range(2)]

def run(full=False):
    cpu=[0.,0.]
    data=dict(cpu=cpu,completed=False,cells=[])
    if not full:
        data['tiny']=toy()
        data['plants']=plants()
        print('controls',data,flush=True)
    else:
        info=json.loads((OUT/'links_pilot.json').read_text())
        assert info['completed']
        cpu[:]=info['cpu']
    original=prior()
    rows,_=messages()
    def wires(rr,f):
        return rr[0][f:f+64],rr[6][f:f+64]
    comparisons=0
    for tag,rr,head in packets(rows):
        if tag in ('restricted','full'): continue
        for f in (1,3):
            assert equality(*wires(rows,f))==equality(*wires(rr,f))
            for a in books():
                for m in menu(a).values():
                    assert m[1:]==remap(m,head)[1:]
                    comparisons+=1
    data['equivalent']=comparisons
    path='links_full.json' if full else 'links_pilot.json'
    for a,(book,starts,_) in books().items():
        ii=starts if full else starts[:1000]
        off=vec(ii)
        for i,(name,m) in enumerate(menu(a).items()):
            for f in (1,3):
                u,v=wires(rows,f)
                for e in (0,1):
                    def run_one(w,indices,other=None,right=None):
                        tic=time.process_time()
                        z=test_links(m,w,book,indices,e,other,right,1490-original[e]-cpu[e])
                        cpu[e]+=time.process_time()-tic
                        return z
                    l=run_one(u,off)
                    r=run_one(v,off)
                    left=[j for j,z in zip(ii,l) if z]
                    right=[j for j,z in zip(ii,r) if z]
                    n=len(left)*len(right)
                    if n>2_000_000: raise Cap('joins')
                    shared=common(u,v)
                    pairs=[(p,q) for p,q in product(left,right)
                           if common(book[p:p+shared+1],book[q:q+shared+1])==shared]
                    s=run_one(u,vec([p for p,q in pairs]),v,vec([q for p,q in pairs])) if pairs else b''
                    if e:
                        assert (l,r,s)==check
                    else: check=l,r,s
                data['cells'].append([a,name,f,len(ii),len(left),len(right),n,len(pairs),sum(s)])
            if i%9==8:
                print(a,name,cpu,[sum(r[j] for r in data['cells']) for j in range(4,9)],flush=True)
                save(path,data)
    data['completed']=True
    save(path,data)

if __name__=='__main__':
    run('--full' in sys.argv)
