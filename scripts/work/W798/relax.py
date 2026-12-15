"""Follow-up 1. No independence or switch consistency required at this step."""
import ctypes as C
from itertools import product
from time import process_time
from common import (TMP,OUT,save,ptr,integer,rng,Model,menu,books,messages,
                    packets,remap,Cap,TIERS)
import json

lib=C.CDLL(str(TMP/'reach.dylib'))
lib.reach.argtypes=[ptr,ptr,integer,integer,ptr,integer,C.c_void_p]
lib.reach.restype=None
lib.reachable.argtypes=[ptr,ptr,integer,integer]
lib.reachable.restype=C.c_uint64

def reach(m,text,n,wire,e):
    assert len(text)>=n+len(wire)-1
    out=C.create_string_buffer(n)
    lib.reach(m.pack((b'',b'')),text,n,len(wire),wire,e,out)
    return out.raw

def controls():
    checked=changing=0
    rand=rng('follow1')
    for _ in range(24):
        n=6
        perm=lambda:bytes(rand.sample(range(n),n))
        q=perm()
        m=Model(perm(),perm(),q[:3],q[3:])
        spec=m.pack((b'',b''))
        for letters in product(range(3),repeat=4):
            text=bytes(letters)
            truth=[0]*n
            for bits in product(range(2),repeat=4):
                d=m.b
                for c,k in zip(text,bits):
                    d=[d[i] for i in m.s]
                    if k:
                        i,j=m.x[c],m.y[c]
                        d[i],d[j]=d[j],d[i]
                for i,v in enumerate(d): truth[v]|=1<<i
            for card,bits in enumerate(truth):
                assert lib.reachable(spec,text,4,card)==bits
                checked+=1
    for a in books():
        source,starts,_=books()[a]
        for m in menu(a).values():
            i=rand.choice(starts)
            x=source[i:i+64]
            r=rand.sample(range(83),a)
            d=m.b
            active=set()
            inactive=set()
            u=bytearray()
            for c in x:
                u.append(d[r[c]])
                d=[d[j] for j in m.s]
                if rand.getrandbits(1):
                    i,j=m.x[c],m.y[c]
                    d[i],d[j]=d[j],d[i]
                    active.add(c)
                else:
                    inactive.add(c)
            assert active&inactive
            for e in [0,1]:
                assert reach(m,x,1,bytes(u),e)==bytes([64])
            changing+=1
    return checked,changing

def run():
    t0=process_time()
    tiny,plants=controls()
    print('checks',tiny,plants,flush=True)
    rows,_=messages()
    previous=json.loads((OUT/'summary.json').read_text())['cpu']
    cpu=[0.,0.]
    result=dict(tiny=tiny,plants=plants,cpu=cpu,packets={},complete=False)
    for tag,rr,head in packets(rows):
        totals={}
        by_cell=[]
        for a,(source,_,_) in books().items():
            for spacing,text in [('spaces',source),('joined',source.replace(bytes([a-1]),b''))]:
                size=len(text)-63 if tag=='full' else 1000
                total=totals[str(a)+spacing]=[size,[0]*6,[0,0],0]
                for name,m0 in menu(a).items():
                    m=remap(m0,head)
                    for frame in (1,3):
                        row=[]
                        survivors=[]
                        for h,n in enumerate(TIERS[0]):
                            wire=rr[h*6][frame:frame+64]
                            for e in range(2):
                                start=process_time()
                                v=reach(m,text,size,wire,e)
                                cpu[e]+=process_time()-start
                                if cpu[e]+previous[e]>1500:
                                    raise Cap('CPU')
                                if not e: first=v
                                else: assert v==first
                            last=max(v)
                            counts=[v.translate(bytes([0])*k+bytes([1])*(256-k)).count(1)
                                    for k in (n,40,64)]
                            row.extend([last,*counts])
                            total[2][h]=max(total[2][h],last)
                            for i,value in enumerate(counts): total[1][h*3+i]+=value
                            survivors.append(counts[-1])
                        total[3]+=survivors[0]*survivors[1]
                        by_cell.append([a,spacing,name,frame,*row])
                if tag=='full':
                    print(a,spacing,total,cpu,flush=True)
        if tag=='full': save('relaxed_full.json',by_cell)
        result['packets'][tag]=totals
        save('relaxed.json',result)
    result['complete']=True
    result['integrated_cpu']=process_time()-t0
    save('relaxed.json',result)
    print(result['integrated_cpu'])

if __name__=='__main__':
    run()
