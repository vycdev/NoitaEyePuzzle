"""Follow-up 4. Lower bounds from first occurrences, no repaired text."""
from collections import Counter
import ctypes as C
import sys
import time
from common import (OUT,TMP,Model,menu,books,messages,packets,rng,save,remap,
                    ptr,integer,Cap)
from practice import encoder, draw
from free import vec

lib=C.CDLL(str(TMP/'edits.dylib'))
lib.edits.argtypes=[ptr,ptr,ptr,C.POINTER(integer),integer,integer,C.c_void_p,C.c_double]
lib.edits.restype=integer

def bounds(m,wire,text,off,e,cap=100):
    n=len(off)
    out=C.create_string_buffer(n)
    sent=lib.edits(m.pack((b'',b'')),wire,text,off,n,e,out,cap)
    if sent<n: raise Cap('CPU')
    return out.raw

def python_bound(m,w,x):
    seen=set()
    by_letter=[Counter() for _ in m.x]
    d=[{card} for card in m.b]
    for g,c in zip(w,x):
        if g not in seen:
            seen.add(g)
            for i,possible in enumerate(d):
                if g in possible: by_letter[c][i]+=1
        d=[d[j] for j in m.s]
        i,j=m.x[c],m.y[c]
        d[i]=d[j]=d[i]|d[j]
    return len(seen)-sum(max(t.values(),default=0) for t in by_letter)

def controls():
    rand=rng('changes')
    n=positive=0
    for a,(book,starts,_) in books().items():
        for m in menu(a).values():
            i=rand.choice(starts)
            x=book[i:i+64]
            slots,on=draw(m,rand)
            for count in (0,1,2,4,8):
                sub=set(rand.sample(range(64),count))
                # Real substitutions may use a completely different pair.
                # Extra exchanges leave each read in the original text.
                for extra in (False,True):
                    w=bytearray()
                    deck=m.b
                    for t,c in enumerate(x):
                        if t in sub and not extra: c=(c+rand.randrange(1,a))%a
                        w.append(deck[slots[c]])
                        deck=[deck[r] for r in m.s]
                        if on[c] and (extra or t not in sub):
                            u,v=m.x[c],m.y[c]
                            deck[u],deck[v]=deck[v],deck[u]
                        if t in sub:
                            u,v=rand.sample(range(83),2)
                            deck[u],deck[v]=deck[v],deck[u]
                    if not count: assert bytes(w)==encoder(m,slots,on)(x)
                    b=python_bound(m,w,x)
                    assert 0<=b<=(2 if extra else 3)*count
                    for e in [0,1]:
                        assert bounds(m,bytes(w),x,vec([0]),e)[0]==b
                    n+=1
                    positive+=b>0
    # Short decks have many recurrences. Compare 64-event cases to
    # an independent forward set implementation with complete observations.
    tiny=0
    for iteration in range(160):
        a=3
        perm=lambda:bytes(rand.sample(range(7),7))
        q=perm()
        m=Model(perm(),perm(),q[:a],q[a:2*a])
        x=bytes(rand.choices(range(a),k=64))
        if iteration%2:
            w=bytes(rand.choices(range(7),k=64))
        else:
            d=m.b
            w=bytearray()
            r=rand.sample(range(7),3)
            edits=set(rand.sample(range(64),1+iteration%5))
            for t,c in enumerate(x):
                if t in edits: c=(c+1)%3
                w.append(d[r[c]])
                d=[d[j] for j in m.s]
                if rand.getrandbits(1):
                    i,j=m.x[c],m.y[c]
                    d[i],d[j]=d[j],d[i]
            w=bytes(w)
            assert python_bound(m,w,x)<=3*len(edits)
        for e in [0,1]:
            assert bounds(m,w,x,vec([0]),e)[0]==python_bound(m,w,x)
        tiny+=1
    assert positive
    return n,positive,tiny

def run(full,limits):
    info=dict(completed=False,cpu=[0.,0.],packets={})
    if not full:
        info['tests']=controls()
        print('controls',info['tests'],flush=True)
    rows,_=messages()
    cpu=info['cpu']
    path='edits_full.json' if full else 'edits_controls.json'
    for tag,rr,head in packets(rows):
        if (tag=='full')!=full:continue
        cells=[]
        for a,(book,starts,_) in books().items():
            used=starts if full else starts[:1000]
            off=vec(used)
            for name,m0 in menu(a).items():
                m=remap(m0,head)
                for f in (1,3):
                    stats=[]
                    for h in (0,6):
                        w=rr[h][f:f+64]
                        for e in (0,1):
                            start=time.process_time()
                            b=bounds(m,w,book,off,e,limits[e]-cpu[e])
                            cpu[e]+=time.process_time()-start
                            if not e: prior=b
                            else: assert b==prior
                        low=min(b)
                        stats.extend([low,b.count(low)])
                    cells.append([a,name,f,*stats])
            if full: print(a,cpu,flush=True)
        for k in (3,5):
            assert min(z[k] for z in cells)>=0
        data=dict(sub=min((z[3]+2)//3+(z[5]+2)//3 for z in cells),
                  extra=min((z[3]+1)//2+(z[5]+1)//2 for z in cells),
                  each=[min(z[k] for z in cells) for k in [3,5]])
        if full: data['cells']=cells
        info['packets'][tag]=data
        print(tag,{k:v for k,v in data.items() if k!='cells'},cpu,flush=True)
        save(path,info)
    info['completed']=True
    save(path,info)

if __name__=='__main__':
    run(sys.argv[1]=='full',list(map(float,sys.argv[2:4])))
