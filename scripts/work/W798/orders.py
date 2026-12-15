"""Follow-up 3. Supplied equality patterns, arbitrary letter order."""
from itertools import permutations, product
from contextlib import contextmanager
import ctypes as C
import sys
import time
import json
from common import (OUT,TMP,Model,menu,books,messages,packets,rng,save,remap,
                    ptr,integer,Cap,banks)
from practice import encoder,safe
from free import vec

FRONTIER='--frontier' in sys.argv
STEM='frontier' if FRONTIER else 'orders'
lib=C.CDLL(str(TMP/(STEM+'.dylib')))
lib.make_index.argtypes=[ptr,integer,C.POINTER(integer),integer,integer]
lib.make_index.restype=C.c_void_p
lib.drop_index.argtypes=[C.c_void_p]
lib.drop_index.restype=None
lib.arbitrary.argtypes=[C.c_void_p,ptr,ptr,integer,integer,C.POINTER(C.c_uint64),
                        C.c_void_p,C.c_double]
lib.arbitrary.restype=integer

@contextmanager
def index(text,starts,n):
    assert max(starts)+n<=len(text)
    handle=lib.make_index(text,len(text),vec(starts),len(starts),n)
    try: yield handle,len(text)
    finally: lib.drop_index(handle)

def check(idx,m,w,k,engine,limit=60):
    handle,size=idx
    stats=(C.c_uint64*67)()
    hits=C.create_string_buffer(size)
    completed=lib.arbitrary(handle,m.pack((b'',b'')),w,k,engine,stats,hits,limit)
    if not completed: raise Cap('CPU')
    return list(stats),hits.raw

def compare(idx,m,w,k,cpu,ceiling):
    for e in range(2):
        t=time.process_time()
        out=check(idx,m,w,k,e,ceiling[e]-cpu[e])
        cpu[e]+=time.process_time()-t
        if e: assert out==first
        else: first=out
    return out

def shuffle_order(m,perm):
    return m._replace(x=bytes(m.x[i] for i in perm),y=bytes(m.y[i] for i in perm))

def controls():
    t0=time.process_time()
    rand=rng('order-tiny')
    total=yes=keys=needs=0
    a=3
    texts=list(map(bytes,product(range(a),repeat=5)))
    texts+=texts[:10]
    starts=[5*i for i in range(len(texts))]
    with index(b''.join(texts),starts,5) as idx:
        for i in range(32):
            n=6+i%2
            def perm(): return bytes(rand.sample(range(n),n))
            q=perm()
            m=Model(perm(),perm(),q[:a],q[a:2*a])
            truth={}
            for p in permutations(range(a)):
                mm=shuffle_order(m,p)
                for R in permutations(range(n),a):
                    if any(m.s[r] in R for r in R): continue
                    for on in product([False,True],repeat=a):
                        if any(on[c] and not safe(mm,R,c) for c in range(a)): continue
                        keys+=1
                        emit=encoder(mm,R,on)
                        for j,t in enumerate(texts):
                            v=truth.setdefault(emit(t),{})
                            v[j]=min(v.get(j,a+1),sum(on))
            examples=rand.sample(sorted(truth),min(32,len(truth)))+[perm()[:5] for _ in range(10)]
            for w in examples:
                for k in range(4):
                    stats,hits=compare(idx,m,w,k,[0.,0.],[60,60])
                    expected={starts[j] for j,u in truth.get(w,{}).items() if u<=k}
                    assert {i for i,v in enumerate(hits) if v&1}==expected
                    if FRONTIER:
                        assert all(hits[starts[j]]&2 for j,u in truth.get(w,{}).items() if u>k)
                    total+=len(starts)
                    yes+=len(expected)
                    if k==3: needs+=sum(v>0 for v in truth.get(w,{}).values())
    assert needs>0
    print('tiny',total,yes,keys,needs,flush=True)
    plants=0
    for a,(book,starts,_) in books().items():
        for i in range(24):
            rand=rng(f'orders/{a}/{i}')
            m=list(menu(a).values())[9*(i%6)]
            for _ in range(100):
                j=rand.choice(starts)
                x=book[j:j+64]
                R=banks(m.s,a).draw(rand)
                mm=shuffle_order(m,rand.sample(range(a),a))
                if mm in menu(a).values(): continue
                choices=[c for c in sorted(set(x[:20])&set(x[48:])) if safe(mm,R,c)]
                if not choices: continue
                enabled=rand.choice(choices)
                on=[c==enabled for c in range(a)]
                w=encoder(mm,R,on)(x)
                if w==encoder(m,R,[False]*a)(x): continue
                with index(x*2,[0,64],64) as idx:
                    lower=compare(idx,m,w,0,[0.,0.],[10,10])[1]
                    if any(z&1 for z in lower): continue
                    if FRONTIER: assert lower.count(2)==2
                    assert sum(z&1 for z in compare(idx,m,w,1,[0.,0.],[10,10])[1])==2
                    plants+=1
                    break
            else: raise AssertionError('no active plant')
    save(STEM+'_checks.json',dict(tests=total,yes=yes,legal=keys,active_required=needs,
                                    plants=plants,cpu=time.process_time()-t0))
    print('plants',plants,time.process_time()-t0,flush=True)

def run(k,mode,maximum):
    assert json.loads((OUT/(STEM+'_checks.json')).read_text())['plants']==48
    rows,_=messages()
    tic=time.process_time()
    cpu=[0.,0.]
    data=dict(k=k,cpu=cpu,completed=False,cells=[])
    path=f'{STEM}_{mode}_{k}.json'
    for a,(book,starts,_) in books().items():
        used=starts if mode=='full' else starts[:1000]
        with index(book,used,64) as idx:
            for tag,rr,head in packets(rows):
                if mode=='pilot' and tag!='restricted':continue
                if mode=='full' and tag!='full':continue
                if mode=='null' and tag=='full':continue
                for name,m0 in list(menu(a).items())[::9]:
                    m=remap(m0,head)
                    for f in (1,3):
                        w=rr[0][f:f+64]
                        try:
                            stats,hits=compare(idx,m,w,k,cpu,maximum)
                        except Cap:
                            data['cap']=[a,tag,name,f]
                            save(path,data)
                            raise
                        z=hits.count(1)+hits.count(3)
                        data['cells'].append([a,tag,name,f,len(used),stats[0],stats[-1],z]+([hits.count(2),hits.count(3)] if FRONTIER else []))
                if tag in ('restricted','full'):
                    print(a,tag,k,cpu,sum(r[5] for r in data['cells']),
                          sum(r[7] for r in data['cells']),flush=True)
                    save(path,data)
    data['completed']=True
    data['integrated']=time.process_time()-tic
    save(path,data)

if __name__=='__main__':
    if sys.argv[1]=='checks': controls()
    else: run(int(sys.argv[2]),sys.argv[1],list(map(float,sys.argv[3:5])))
