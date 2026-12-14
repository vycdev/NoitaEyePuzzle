"""Crib-only impossibility test for short periodic additive turns."""
import random
from itertools import product
from collections import defaultdict, Counter
from common import *

native=C.CDLL(str(TMP/'period.so'))
native.samephase.argtypes=[V,V,I,I,I,V,I,I,V]
native.samephase.restype=I
native.cycle.argtypes=[V,V,I,I,I,V,V,I,I,V]
native.cycle.restype=None


def local(text,idx,n,y,p,alt):
    ans=(I*len(idx))()
    h=native.samephase(text,idx.buffer_info()[0],len(idx),n,len(y),y,p,alt,ans)
    return list(ans[:h])


def records(src,idx,y,p,n):
    out=[]
    for j in idx:
        s=src[j:j+len(y)]
        d={}
        for t,v in enumerate(y):
            key=t%p,(v+(s[t-1] if t else 0))%n
            assert d.setdefault(key,s[t])==s[t]
        out.append((j,d))
    return out


def posted(L,R,alt,cap=2000000):
    idx=defaultdict(lambda:defaultdict(int))
    if alt:L,R=R,L
    for j,(_,d) in enumerate(R):
        for key,x in d.items():idx[key][x]|=1<<j
    blocked={}
    for k,row in idx.items():
        total=sum(row.values())
        if alt:
            blocked[k]={x:sum(z for name,z in row.items() if x!=name) for x in row}
        else:blocked[k]={x:total^val for x,val in row.items()}
        blocked[k][-1]=total
    start=(1<<len(R))-1
    pairs=[];inspections=0
    for i,d in L:
        mask=start
        for key,x in d.items():
            inspections+=1
            r=blocked.get(key)
            if r:mask&=~r.get(x,r[-1])
            if not mask:break
        while mask:
            j=R[(mask&-mask).bit_length()-1][0]
            if len(pairs)>=cap:raise TimeoutError
            pairs.append((j,i) if alt else (i,j))
            mask&=mask-1
    return sorted(pairs),inspections


def check(src,n,ys,p,pairs,alt):
    arr=array.array('i',(i for ij in pairs for i in ij))
    out=C.create_string_buffer(len(pairs))
    native.cycle(src,arr.buffer_info()[0],len(pairs),n,len(ys[0]),ys[0],ys[1],p,alt,out)
    return out.raw


def trial(src,idx,ys,p,n):
    localsets=[]
    for y in ys:
        lst=local(src,idx,n,y,p,0)
        assert lst==local(src,idx,n,y,p,1)
        localsets.append(records(src,lst,y,p,n))
    pk,index=posted(*localsets,0)
    reverse,probes=posted(*localsets,1)
    assert pk==reverse
    out=check(src,n,ys,p,pk,0)
    assert out==check(src,n,ys,p,pk,1)
    return dict(period=p,local=list(map(len,localsets)),probes=[index,probes],
                candidates=len(pk),equal=sum(i==j for i,j in pk),counts=[out.count(i) for i in range(3)]),pk,out


def controls():
    rng=random.Random(742);stats=Counter()
    for _ in range(420):
        n=rng.randrange(3,8);A=3;L=rng.randrange(3,9)
        p=rng.randrange(1,min(4,L)+1)
        src=bytes(rng.randrange(A) for _ in range(3*L))
        idx=array.array('i',[0,L,2*L])
        ys=[bytes(rng.randrange(n) for _ in range(L)) for j in range(2)]
        r,pk,out=trial(src,idx,ys,p,n)
        actual=dict(zip(pk,out))
        for i,j in product(idx,repeat=2):
            valid=False
            for tail in product(range(n),repeat=p-1):
                turns=(0,)+tail
                book={}
                ok=True
                for off,y in zip((i,j),ys):
                    for t,z in enumerate(y):
                        a=turns[t%p]+(src[off+t-1] if t else 0)
                        b=(a+z)%n
                        if book.setdefault(b,src[off+t])!=src[off+t]:ok=False;break
                    if not ok:break
                if ok:valid=True;break
            stats['tiny']+=1
            if valid:assert actual.get((i,j))==2
            stats['tiny_supported']+=valid
            stats['stage_'+str(actual.get((i,j),-1))]+=1
    for st in settings():
        if st.sel!='key' or st.word!=WORDS[0]:continue
        src,starts,_=source(st.lang)
        idx=array.array('i',[rng.choice(starts),rng.choice(starts)])
        book=list(st.book);rng.shuffle(book)
        for p in range(1,8):
            turns=[rng.randrange(82) for _ in range(p)]
            ys=[]
            for i in idx:
                y=[];prev=0;prior=st.initial_prev();gs=[]
                for t,x in enumerate(src[i:i+64]):
                    a=prev+turns[t%p]
                    y.append(rng.choice([z for z in range(82) if book[(a+z)%82]==st.alpha[x]]))
                    prev=x
                    prior=[v for v in st.B if v!=prior][y[-1]]
                    gs.append(prior)
                assert packet(st,gs).y==bytes(y)
                ys.append(bytes(y))
            r,pk,out=trial(src,idx,ys,p,82)
            assert dict(zip(pk,out))[tuple(idx)]==2
            stats['plants']+=1
    return stats


def main():
    before=time.process_time()
    ctrl=controls()
    print(ctrl,flush=True)
    wires,_=inputs()
    rows=[]
    for st in settings():
        if st.sel!='key' or st.word!=WORDS[0]:continue
        src,idx,_=source(st.lang)
        gs=[w[st.start:st.start+64] for w in wires]
        ys=[packet(st,g).y for g in gs]
        assert ys==[packet(st,g,True).y for g in gs]
        for p in range(1,8):
            r,_,_=trial(src,idx,ys,p,82)
            r.update(frame=st.start,deck=st.deck,lang=W.LANGS[st.lang])
            rows.append(r)
            if p==7:print(r,round(time.process_time()-before,3),flush=True)
            if time.process_time()-before>=1500:raise TimeoutError
    save('period.json',dict(cpu=time.process_time()-before,controls=ctrl,cells=rows))


if __name__=='__main__':main()
