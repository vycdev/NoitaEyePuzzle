"""Prove independence of any three nonreset digits by deleting clock groups."""
from math import comb
from itertools import combinations
from copy import copy
from scan import *
from residual import hitting
from test import plant as verse

def local(events,f):
    union=set()
    bad=[]
    for group in events.values():
        common=-1
        for p,i,s in group:common&=s
        if common:continue
        union.update(i-f for p,i,s in group)
        for k in range(1,len(group)+1):
            for obs in combinations(group,k):
                common=-1
                for p,i,s in obs:common&=s
                removed={i-f for p,i,s in obs}
                if not common and not any(q<=removed for q in bad):bad.append(removed)
    q=hitting(bad)
    # Check by direct deletion of whole clocks, including multiple
    # panels at one clock and duplicate sightings of the same pair.
    touched=[group for group in events.values() if any(i-f in union for p,i,S in group)]
    def valid(delset):
        for group in touched:
            allowed=-1
            for p,i,S in group:
                if i-f not in delset:allowed&=S
            if not allowed:return False
        return True
    assert q==next(k for k in range(len(union)+1) if any(valid(z) for z in combinations(sorted(union),k)))
    return q,union

def schedule(T,q,union,k=3,size=6):
    if q>k:return []
    remaining=sorted(set(range(1,T))-union)
    blocks=[remaining[i:i+size] for i in range(0,len(remaining),size)]
    return [sorted(union.union(*row)) for row in combinations(blocks,min(k-q,len(blocks)))]

def controls(proc,cat):
    r=rng('short-clock')
    for _ in range(250):
        T=r.randrange(5,12)
        events=defaultdict(list)
        for i in range(1,T):
            for p in range(3):events[r.randrange(4)].append((p,i,r.randrange(1,16)))
        q,union=local(events,0)
        tests=schedule(T,q,union,size=2)
        for wrong in combinations(range(1,T),3):
            if all(any(all((S>>x)&1 for p,i,S in group if i not in wrong) for x in range(4))
                   for group in events.values()):
                assert any(set(wrong)<=set(z) for z in tests)
    rows=[]
    for cid in IDS:
        c,old,js,word,first,d,U,V=verse(cid,1,'independent','clock-damage')
        altered=copy(c)
        altered.tape=c.tape[:]
        T=max(map(len,js))
        wrong=r.sample(range(1,T),3)
        for t in wrong:altered.tape[t]=(c.tape[t]+r.randrange(1,30))%30
        w=[emit(altered,seq[:c.frame],letters,first,U,V) for seq,letters in zip(old,js)]
        ys=I.traces(c,w)[0]
        replay(altered,w,ys,first,U,V,js)
        R,ed,rev,ev=groups(c,w,ys)
        q,union=local(ev,c.frame)
        assert q<=3
        omitted=next(row for row in schedule(T,q,union) if set(wrong)<=set(row))
        for (g,h),group in ev.items():
            assert all(i-c.frame in omitted or S&(1<<((U[g]-V[h])%30)) for p,i,S in group)
        z=submit(proc,c,w,5,cat[30].index(c.C),1,0.5,omitted)
        assert z['yes'] or z['unknown']
        rows.append([cid,q,len(omitted),z['yes'],z['nodes']])
    return rows

def run(proc,fast,cat,samples,budget,k=3):
    py=process_time()
    task=[]
    report=[]
    for name,wires,decks in samples:
        for cid in IDS:
            c=I.cell(cid,decks)
            ys=I.traces(c,wires)[0]
            R,ed,rev,ev=groups(c,wires,ys)
            q,union=local(ev,c.frame)
            T=max(map(len,ys))
            tests=schedule(T,q,union,k=k) if R else []
            row=dict(name=name,cid=cid,total=comb(T-1,k),reset=bool(R),q=q,union=sorted(union),
                     grouped=len(tests),proof=0,local=0,nodes=0,checked=0,unresolved=[])
            report.append(row)
            for i,omitted in enumerate(tests):
                task.append((row,c,wires,i,omitted))
    a=b=0.
    turns=[]
    for turn,p in enumerate((proc,fast)):
        retry=[]
        for i,(row,c,wires,j,omitted) in enumerate(task):
            room=budget-4-max(a,b)-(process_time()-py)
            if room<0.5:
                retry.extend(task[i:])
                break
            cap=min(.03 if len(samples)>1 else .2,room) if turn==0 else min(3,room/(len(task)-i))
            z=submit(p,c,wires,5,cat[30].index(c.C),cap,cap,omitted)
            a+=z['cpu']-z['b'];b+=z['cpu']-z['a']
            if z['proof'] or z['local']:
                for key in ('proof','local','nodes','checked'):row[key]+=z[key]
            else:retry.append((row,c,wires,j,omitted))
        turns.append([len(task),len(retry),process_time()-py,a,b])
        print(len(samples),turns[-1],flush=True)
        task=retry
        if not task:break
    for row,c,wires,j,omitted in task:row['unresolved'].append(j)
    for row in report:
        assert row['proof']+row['local']+len(row['unresolved'])==row['grouped']
    return dict(cases=report,turns=turns)

if __name__=='__main__':
    I.prepare()
    with process('scan') as proc,process('weighted') as fast:
        cat,_=catalogue(proc)
        catalogue(fast)
        report=dict(practice=controls(proc,cat),tiny=250)
        w,_=public()
        samples=list(packets(w))
        for label,group,budget in (('null',samples[:-1],110),('eyes',samples[-1:],200)):
            report[label]=run(proc,fast,cat,group,budget)
            save('digits',report)
