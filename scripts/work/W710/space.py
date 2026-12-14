"""All placements of one space letter, arbitrary runs, fixed nonspace order."""
from common import C,GEN,OUT,P,S,I,H,bind,BOOKS,book,panels,random,time,write,indep,decks,digest,check
from masks import patterns,Set
from short_verify import distinct,slots,project,pattern
from collections import Counter
import json

scan=bind(C.CDLL(str(GEN/'space.dylib')),'space_scan',[S,I,S,S,I,I,P,I,I,P,P],I)
CAP=2000000

def local(deck,prev,w,src,sp):
    v=patterns(deck,w[:32],prev)
    buf=(Set*1000000)()
    stats=(H*2)()
    n=scan(deck,prev,w,src,len(src),sp,(Set*len(v))(*v),len(v),len(buf),buf,stats)
    assert n>=0
    data=buf[:n]
    assert data==sorted(set(data))
    return [(x>>32,x&0xffffffff) for x in data],dict(total=stats[0],screened=stats[1],hits=n,
                none=sum((x&0xffffffff)==0 for x in data),sha=digest(bytes(buf)[:8*n]))

def restore(src,sp,a,m,k):
    t=iter(src[a:a+k])
    return bytes(sp if m>>j&1 else next(t) for j in range(k))

def joined(deck,prev,w,z,src,sp,left,right):
    u,v=project(deck,prev,w),project(deck,prev,z)
    examined=[]
    hist=[]
    depth=0
    tries=0
    frontier=None
    for k in (32,48,64):
        if k==32:
            candidates=((i,m,j,n) for i,m in left for j,n in right)
        else:
            def ext(tape):
                options={}
                for x in patterns(deck,tape[:k],prev):
                    options.setdefault(x&((1<<(k-16))-1),[]).append(x)
                return options
            l,r=ext(w),ext(z)
            candidates=((i,m,j,n) for i,m0,j,n0 in frontier
                        for m in l.get(m0,()) if i+k-bin(m).count('1')<=len(src)
                        for n in r.get(n0,()) if j+k-bin(n).count('1')<=len(src))
        passed=[]
        count=0
        for i,m,j,n in candidates:
            if tries==CAP:
                return dict(cap=True,examined=tries,tiers=hist)
            count+=1
            tries+=1
            a=restore(src,sp,i,m,k)
            b=restore(src,sp,j,n,k)
            t,_=check(deck,prev,w[:k],z[:k],a,b)
            depth=max(depth,t)
            # Independent complete tape IDs and recursive start-set branching.
            joint={c:u(p) for c,p in pattern(a).items()}
            for c,q in pattern(b).items():
                joint[c]=joint[c]&v(q) if c in joint else v(q)
            feasible=all(joint.values()) and distinct([slots(x) for x in joint.values()])
            assert (t==k)==feasible
            if feasible: passed.append((i,m,j,n))
        examined.append(count)
        hist.append(len(passed))
        frontier=passed
        if not frontier: break
    return dict(cap=False,examined=examined,tiers=hist,best_within_local_pairs=depth)

def controls():
    rng=random.Random(710)
    by=Counter()
    for lang in BOOKS:
        text,_=book(lang)
        sp=len(BOOKS[lang][1])
        allletters=text.replace(bytes([sp]),b'')
        for d in decks().values():
            for kind in (0,1,2):
                start=rng.randrange(len(allletters)-165)
                src=allletters[start:start+165]
                masks=[0,(1<<63)|1|(1<<31),3|(3<<9)|(3<<45)]
                m=masks[kind]
                a,b=(restore(src,sp,i,m,64) for i in (0,70))
                heads=rng.sample(range(83),30)
                steps=rng.choices(range(1,83),k=30)
                tapes=[[d[(h+t*s)%83] for t in range(83)] for h,s in zip(heads,steps)]
                p=tapes[a[0]][0]
                u,v=bytes(indep.encode(tapes,a,p)),bytes(indep.encode(tapes,b,p))
                s,_=local(d,p,u,src,sp)
                t,_=local(d,p,v,src,sp)
                assert (0,m&0xffffffff) in s and (70,m&0xffffffff) in t
                r=joined(d,p,u,v,src,sp,s,t)
                assert not r['cap'] and r['tiers'][-1]>0 and len(r['tiers'])==3
                by[['no_spaces','boundary','consecutive'][kind]]+=1
    return by

def main():
    start=time.monotonic()
    checks=controls()
    print(checks,flush=True)
    records={}
    ws,_=panels()
    for lang in BOOKS:
        text,_=book(lang)
        sp=len(BOOKS[lang][1])
        src=text.replace(bytes([sp]),b'')
        for name,d in decks().items():
            for f,(w,z) in ws.items():
                prev=-1 if f==1 else 5
                key=f'{lang}-{name}-c{f}'
                tic=time.monotonic()
                left,a=local(d,prev,w,src,sp)
                right,b=local(d,prev,z,src,sp)
                r=joined(d,prev,w,z,src,sp,left,right)
                records[key]=dict(letters=len(src),local=[a,b],joint=r,seconds=time.monotonic()-tic)
                print(key,a['hits'],b['hits'],r,records[key]['seconds'],flush=True)
    write('space.json',dict(controls=checks,eye=records,seconds=time.monotonic()-start))

if __name__=='__main__':
    main()
