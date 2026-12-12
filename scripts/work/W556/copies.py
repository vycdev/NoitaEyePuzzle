"""Are skeletons relying on repeated triples or shared openings?"""
from skeleton import call
from guide import OUT,rng,load
from stems import BASE
from collections import defaultdict, Counter
from itertools import combinations
from statistics import median
import time,json

def lock(d,triples):
    fixed={n:set(range(24)) for n in d}
    hits=defaultdict(list)
    for n,b in d.items():
        for j in range(1,len(b)-2):
            hits[tuple(b[j:j+3])].append((n,j))
    if triples:
        for pos in hits.values():
            if len(pos)>1:
                for n,j in pos:fixed[n].update(range(j,j+3))
    return {n:sorted(set(range(len(b)))-fixed[n]) for n,b in d.items()}

def draw(d,free,arm,i):
    g=rng(arm,i)
    packet=[]
    for n,b in d.items():
        at=free[n]
        u=[b[j] for j in at]
        a=b.copy()
        while True:
            g.shuffle(u)
            for j,x in zip(at,u):a[j]=x
            if all(x!=y for x,y in zip(a,a[1:])):break
        assert sorted(b)==sorted(a) and all(b[j]==a[j] for j in set(range(len(b)))-set(at))
        packet.extend(a[1:])
    return packet

def main():
    tic=time.monotonic()
    d=load()
    clocks=[i for b in d.values() for i in range(1,len(b))]
    v=sum([b[1:] for b in d.values()],[])
    obs,rows=call([v],True)
    audit={9:Counter(),6:Counter()}
    for n,p,exact,*loc in rows:
        words=BASE[-n:]
        pos=[j for j,x in zip(loc,words) if x=='THE']
        cuts=[tuple(v[j:j+3]) for j in pos]
        k=audit[n]
        k['all']+=1
        k['shared']+=len(set(cuts))<len(cuts)
        k['shared_clock']+=any(v[i:i+3]==v[j:j+3] and clocks[i]==clocks[j] for i,j in combinations(pos,2))
        k['uses_head']+=any(min(clocks[j:j+len(x)])<24 for j,x in zip(loc,words))
        k['shared_opening']+=any(v[i:i+3]==v[j:j+3] and clocks[i]==clocks[j] and clocks[i]<=21 for i,j in combinations(pos,2))
        k['shared_DEF_E']+=n==9 and clocks[loc[0]]==clocks[loc[3]]
    print(audit,flush=True)
    results={}
    for arm in ['head24','copies']:
        free=lock(d,arm=='copies')
        print(arm,list(map(len,free.values())),flush=True)
        a=[]
        for i in range(0,999,50):
            packets=[draw(d,free,arm,j) for j in range(i,min(i+50,999))]
            a.extend(call(packets,False)[0])
        assert len(a)==999
        results[arm]=dict(free=list(map(len,free.values())),scores=a)
        for o,q in zip(obs[0],zip(*a)):
            print(arm,o,min(q),median(q),max(q),sum(x>=o for x in q),flush=True)
    elapsed=time.monotonic()-tic
    print(elapsed)
    (OUT/'copies.json').write_text(json.dumps(dict(audit=audit,results=results,seconds=elapsed))+'\n')
if __name__=='__main__':main()
