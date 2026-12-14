"""Exact equal-prefix maximum with block elimination on initial slots."""
from common import C,GEN,OUT,P,S,I,H,bind,Index,panels,BOOKS,book,packets,time,json,write
from collections import Counter

join=bind(C.CDLL(str(GEN/'short.dylib')),'shorter_join',[P,S,I,S,S,I,H,C.POINTER(H)])

def evaluate(idx,deck,prev,w,z,minimum=1):
    budget=2000000
    steps=[]
    for k in range(max(16,minimum),minimum-1,-1):
        a=(H*37)()
        join(idx.ptr,deck,prev,w,z,k,budget,a)
        budget-=a[2]
        steps.append([k,*a[:3]])
        if a[3]:
            return dict(cap=True,steps=steps,depth=-1)
        if sum(a[4:]):
            t=max(i for i,v in enumerate(a[4:]) if v)
            return dict(cap=False,steps=steps,depth=t,count=a[4+t],exact=a[4+k:4+t+1])
    return dict(cap=False,steps=steps,depth=0,count=0)

def main():
    tic=time.monotonic()
    ds=list(packets())
    ws,_=panels()
    primary=json.loads((OUT/'primary.json').read_text())
    observed={}
    meters=[]
    for lang in BOOKS:
        codes,_=book(lang)
        with Index(codes) as idx:
            for name in ('D9','D'):
                for frame,(w,z) in ws.items():
                    tag=f'{lang}-{name}-c{frame}'
                    r=evaluate(idx,ds[0][name],-1 if frame==1 else 5,w,z)
                    for k,n,m,_ in r['steps']:
                        assert [n,m]==[sum(a['domain'][k:])+sum(a['matching'][k:]) for a in primary['eye'][tag]['local']]
                    observed[tag]=r
                    print(tag,r,flush=True)
    observed_s=time.monotonic()-tic
    # In a packet, after one positive decision only a strictly higher level matters.
    scores=[0]*200
    cuts=[0]*200
    trials=[0]*200
    for lang in BOOKS:
        codes,_=book(lang)
        with Index(codes) as idx:
            for name in ('D9','D'):
                for frame,(w,z) in ws.items():
                    tag=f'{lang}-{name}-c{frame}'
                    t0=time.monotonic()
                    for i in range(1,200):
                        r=evaluate(idx,ds[i][name],-1 if frame==1 else 5,w,z,max(1,scores[i]+1))
                        trials[i]+=sum(row[-1] for row in r['steps'])
                        if r['cap']: cuts[i]+=1
                        scores[i]=max(scores[i],r['depth'])
                    meters.append([tag,time.monotonic()-t0])
                    print(meters[-1],sum(cuts),Counter(scores[1:]),flush=True)
    scores[0]=max(a['depth'] for a in observed.values())
    cuts[0]=sum(a['cap'] for a in observed.values())
    trials[0]=sum(x[-1] for r in observed.values() for x in r['steps'])
    p=(1+sum(s>=scores[0] or n>0 for s,n in zip(scores[1:],cuts[1:])))/200
    write('short.json',dict(eye=observed,scores=scores,caps=cuts,trials=trials,
           upper=p,timing=meters,observed_s=observed_s,seconds=time.monotonic()-tic))

if __name__=='__main__':
    main()
