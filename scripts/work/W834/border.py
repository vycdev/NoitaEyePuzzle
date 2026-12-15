"""Frame equivalence for arbitrary clocks, weighted rechecks and equal periods."""
from collections import Counter, defaultdict
from time import process_time,monotonic
import json
import sys
from model834 import Packet, cell, P, prepare, save, OUT
from slots import process
from classes import trial, practice


def frame(full,short):
    assert full.reset and short.reset and full.c.frame==1 and short.c.frame==3
    assert full.B==short.B and full.lists==short.lists
    def allowed(d,p,t):
        pair,r=d.rev[p,t]
        return pair,{(x+d.K[t])%30 for x in r}
    first=[]
    for t in (1,2):
        pairs,choices=zip(*(allowed(full,p,t) for p in range(9)))
        assert len(set(pairs))==1 and set.intersection(*choices)
        first.append([pairs[0],sorted(set.intersection(*choices))])
    for p,t in short.rev:
        assert allowed(full,p,t+2)==allowed(short,p,t)
    assert len(full.rev)==len(short.rev)+18
    # Slot class equality for every K follows from equal physical history and deck.
    for k in range(1,84):
        assert [full.c.B.index(x)%k for x in range(83)]==[short.B.index(x)%k for x in range(83)]
    return dict(first=first,common=len(short.rev),ks=83)


def run():
    start=process_time()
    w,_=prepare(True)
    jobs={cid:Packet(cell(cid),w) for cid in P.IDS}
    audit={cid:frame(jobs[cid],jobs[cid+1]) for cid in P.IDS[::2]}
    old=json.loads((OUT/'classes_eyes.json').read_text())
    known={(cid,k):z for _,cid,l,k,z in old['details'] if l=='clock'}
    equal={}
    retries={}
    elapsed=0
    with process() as direct,process('weighted') as other:
        for cid,d in jobs.items():
            tests=equal[cid]={}
            for k in range(14,27):
                z=trial(direct,d,k,k,.5)
                elapsed+=z.get('cpu',0)
                tests[k]=[z]
                if z['status']=='cap':
                    a=trial(other,d,k,k,3,2000000-z['splits'])
                    elapsed+=a.get('cpu',0)
                    tests[k].append(a)
            print(cid,Counter(z[-1]['status'] for z in tests.values()),round(elapsed,3),flush=True)
        todo=[]
        for cid in P.IDS[::2]:
            for k in range(1,84):
                prev=[known.get((i,k),{}) for i in [cid,cid+1]]
                if not any(z.get('status')=='cap' for z in prev):
                    continue
                if any(z.get('status') in ('no','edge','yes') for z in prev):
                    continue
                todo.append((k,cid,2000000-sum(z.get('splits',0) for z in prev)))
        for j,(k,cid,limit) in enumerate(sorted(todo)):
            rem=395-elapsed-(process_time()-start)
            if rem<=1:
                break
            cap=min(rem-0.8,max(1,rem/(len(todo)-j)))
            z=trial(other,jobs[cid],k,None,cap,limit)
            elapsed+=z.get('cpu',0)
            retries.setdefault(cid,{})[k]=z
            print(k,cid,z['status'],z.get('splits',0),round(elapsed,2),flush=True)
    return dict(cpu=elapsed+process_time()-start,frame=audit,equal=equal,retries=retries)


if __name__=='__main__':
    mode=sys.argv[1]
    wall=monotonic()
    if mode=='controls':
        prepare()
        with process('weighted') as p:
            out=practice(p)
    else:
        out=run()
    save('border_'+mode,dict(wall=monotonic()-wall,**out))
