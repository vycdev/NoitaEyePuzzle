"""Selector-free 64-character excerpts with any subset of spaces omitted."""
import random
from itertools import product
from common import *
from free import reverse_check, build, joint
from collections import Counter

libsp=C.CDLL(str(TMP/'spacing.so'))
libsp.windows.argtypes=[I,I,I,V,I,V,V,I,I,V,V,C.c_double]
libsp.windows.restype=I


def scan(p,data,mode,seconds=1500):
    cap=65536
    ans=(C.c_uint64*(2*cap))()
    levels=(C.c_uint64*len(p.y))()
    z=libsp.windows(p.n,p.A-1,len(p.y),data,len(data),p.k,p.y,mode,cap,ans,levels,seconds)
    if z<0:raise TimeoutError
    return sorted(zip(ans[:2*z:2],ans[1:2*z:2])),list(levels)


def materialize(p,data,record):
    pos,mask=record
    x=bytearray()
    for i in range(len(p.k)):
        if data[pos]==p.A-1 and not (mask>>i)&1:pos+=1
        assert (data[pos]==p.A-1)==bool((mask>>i)&1)
        x.append(data[pos]);pos+=1
    s=bytes(x)
    names={}
    for x,a,b,q in p.events(s):assert names.setdefault(b,x)==x
    return s


def brute(p,src):
    spaces=[j for j,s in enumerate(src) if s==p.A-1]
    result=set()
    for keep in product((False,True),repeat=len(spaces)):
        use={j for j,t in zip(spaces,keep) if t}
        seq=[(j,x) for j,x in enumerate(src) if x!=p.A-1 or j in use]
        for j in range(len(seq)+1-len(p.k)):
            text=bytes(x for _,x in seq[j:j+len(p.k)])
            names={};mask=0
            for i,(x,a,b,q) in enumerate(p.events(text)):
                if names.setdefault(b,x)!=x:break
                if x==p.A-1:mask|=1<<i
            else:result.add((seq[j][0],mask))
    return sorted(result)


def controls():
    rng=random.Random(742);hits=0;ct=0
    for _ in range(600):
        n=rng.randrange(4,10);A=rng.randrange(3,n+1)
        s=b' '.join(bytes([rng.randrange(A-1) for _ in range(rng.randrange(1,4))]) for _ in range(6))
        s=s.replace(b' ',bytes([A-1]))
        t=rng.randrange(1,9)
        p=Packet(n,A,bytes(rng.randrange(n) for _ in range(t)),bytes(rng.randrange(n) for _ in range(t)),bytes(t*(n+1)))
        expected=brute(p,s)
        assert expected==scan(p,s,0)[0]==scan(p,s,1)[0]
        hits+=len(expected)
        for rec in expected:materialize(p,s,rec)
    for st in settings():
        if st.sel!='key':continue
        src,starts,_=source(st.lang)
        st.book=''.join(rng.sample(st.book,len(st.book)))
        x=starts[rng.randrange(len(starts)-100)]
        data=src[x:x+160]
        s=bytes(v for v in data if v!=len(st.alpha)-1 or rng.getrandbits(1))[:64]
        assert s!=data[:64] and len(st.alpha)-1 in s and len(s)==64
        gs=W.encode(st,''.join(st.alpha[v] for v in s))
        p=packet(st,gs)
        a,b=[scan(p,data,mode)[0] for mode in (0,1)]
        assert a==b and any(materialize(p,data,rec)==s for rec in a)
        ct+=1
    return dict(tiny=600,tiny_hits=hits,plants=ct)


def main():
    ctrl=controls()
    print(ctrl,flush=True)
    wires,_=inputs()
    cells=[];cpu=[0.,0.]
    for st in settings():
        if st.sel!='key':continue
        gs=[w[st.start:st.start+64] for w in wires]
        data=source(st.lang)[0]
        ps=[packet(st,g) for g in gs]
        side=[];ct=[];levels=[]
        for p,g in zip(ps,gs):
            check=packet(st,g,True)
            pairs=[]
            for mode,pp in enumerate([p,check]):
                t=time.process_time()
                pairs.append(scan(pp,data,mode,1500-cpu[mode]))
                cpu[mode]+=time.process_time()-t
            a,b=pairs
            assert a[0]==b[0]
            levels.append([a[1],b[1]])
            ct.append(len(a[0]))
            side.append([materialize(p,data,r) for r in a[0]])
        raw=[b''.join(v) for v in side]
        lists=[{i:build(p,s,i,64) for i in range(0,len(s),64)} for p,s in zip(ps,raw)]
        hits,ij=joint(*lists,82-len(st.alpha),Counter())
        if ij:
            seq=b''.join(s[i:i+64] for s,i in zip(raw,ij))
            reverse_check(ps,seq,(0,64),(64,64),st,gs)
        cells.append(dict(cell=label(st),local=ct,hits=hits,steps=levels))
        if len(cells)%4==0:print(len(cells),ct,cpu,flush=True)
    save('spacing.json',dict(cpu=cpu,controls=ctrl,cells=cells))


if __name__=='__main__':main()
