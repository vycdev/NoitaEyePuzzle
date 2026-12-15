"""One panel at a time, retaining all original scan intervals in the E3 comparison."""
from collections import Counter
from conditional import test, groups
from data815 import base,L,CORE,select,detector
from search import cap
from run import save, Timer


def comparison(p,c,target,condition,hits):
    row=L.EYES[p]
    classes=groups(row[c:c+28])
    sets=[[v for v in classes if len(v)==n] for n in (1,2)]
    count=Counter()
    for attempt in range(100000):
        rng=base.stream('W815','single',p,int(condition),attempt)
        x=row[:]
        for s in sets:
            for a,b in zip(s,rng.sample(s,len(s))):
                for j in a:
                    x[c+j]=row[c+b[0]]
        count['attempts']+=1
        if x[c]==x[c-1] or x[c+27]==x[c+28]:
            count['boundary']+=1
            continue
        assert groups(x[c:c+28])==classes and Counter(x)==Counter(row)
        ct=L.EYES[:]
        ct[p]=x
        exact=detector.enumerate_intervals(ct)==hits
        if condition and not exact:
            count['other_hits']+=1
            continue
        a=select(ct)[0]
        if exact:
            assert a=={CORE:28}
        hit=any(test(ct,v,1) for v in a)
        if count['n']<30:
            assert hit==any(test(ct,v,0) for v in a)
        count.update(dict(n=1,selected=hit,same_anchor=CORE in a,exact=exact,
                          exact_and_selected=exact and hit,empty=not a))
        if count['n']==target:
            break
    if count['n']<target:
        return dict(counts=count,capped=True)
    tail=(count['selected']+1)/(target+1)
    return dict(counts=count,tail=tail,adjusted=min(1.,5*tail))


def run():
    t=Timer()
    data={}
    hits=detector.enumerate_intervals(L.EYES)
    for p,c in [CORE[0],*CORE]:
        cond=not data
        label='exact' if cond else L.NAMES[p]
        data[label]=comparison(p,c,4999 if cond else 1999,cond,hits)
        print(label,data[label],t.end()['cpu'],flush=True)
        save('single',dict(arms=data,timing=t.end()))


if __name__=='__main__':
    cap()
    run()
