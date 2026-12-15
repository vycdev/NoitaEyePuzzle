"""Exhaust both mark policies on all small observations by direct forward enumeration."""
from setup814 import save
from decision814 import decide,visit
from collections import Counter
import itertools as it
import time

def oracle(n,b,s,q,d,length,limit):
    # Enumerate *all* read paths and visit bits. A consistent bit table
    # is exactly a path with no differently marked occurrences of one r.
    paths=[]
    for visits in it.product(range(n),repeat=length):
        for mask in it.product(range(2),repeat=length):
            deck=b
            out=[]
            forbidden=set()
            for x,k in zip(visits,mask):
                out.append(deck[x])
                deck=[deck[j] for j in s]
                if k:
                    a,c=q[x],q[(x+d)%n]
                    deck[c],deck[a]=deck[a],deck[c]
                forbidden.add(deck.index(out[-1]))
            bank=set(visits)
            if bank & forbidden or len(bank)>limit: continue
            paths.append((bytes(out),bank,forbidden,{x for x,k in zip(visits,mask) if k},
                          {x for x,k in zip(visits,mask) if not k}))
    yes=[set(),set()]
    for a,h,i,j,k in paths:
        for b1,l,m,o,p in paths:
            bank=h|l
            if len(bank)>limit or bank&(i|m): continue
            yes[1].add((a,b1))
            if not (j|o)&(k|p): yes[0].add((a,b1))
    return yes

def check(n,length,limit):
    start=time.process_time()
    count=Counter()
    b=bytes(range(n))
    seq=list(map(bytes,it.product(b,repeat=length)))
    cap_test=False
    for s,q in it.product(map(bytes,it.permutations(b)),repeat=2):
        for d in range(1,n):
            want=oracle(n,b,s,q,d,length,limit)
            for pair in it.product(seq,repeat=2):
                count['cases']+=1
                for mode in [0,1]:
                    verdict=pair in want[mode]
                    count['yes'+str(mode)]+=verdict
                    for route in [0,1]:
                        tag,t,x=decide(pair,b,s,q,d,mode,route,limit)
                        assert tag!='cap' and (tag=='pass')==verdict
                        if mode:
                            _,time2,num=visit(pair,b,s,q,d,route,limit)
                            assert t==time2
                            count['join_splits']+=num
                        if x and not cap_test:
                            assert decide(pair,b,s,q,d,mode,route,limit,cap=0)[0]=='cap'
                            cap_test=True
                        count['splits']+=x
                        if not mode and not route:
                            count[tag]+=1
    assert cap_test and count['earlier']>0 and count['yes1']>count['yes0']
    count['cpu']=time.process_time()-start
    return count

if __name__=='__main__':
    results={}
    for n,l,k in [(3,3,2),(4,2,3)]:
        results[n]=check(n,l,k)
        print(n,results[n],flush=True)
    save('tiny',dict(confirmed=True,counts=results))
