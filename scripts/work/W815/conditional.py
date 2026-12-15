"""Randomize the names across core equality classes of equal multiplicity."""
from collections import Counter,defaultdict
from data815 import L, CORE, select, base
from everywhere import supplied
from search import positions,extract,cap
from run import save, Timer


def groups(row):
    d=defaultdict(list)
    for i,x in enumerate(row):
        d[x].append(i)
    return sorted(tuple(v) for v in d.values())


def randomize(arm,i):
    rng=base.stream('W815','conditional',arm,i)
    ct=[r[:] for r in L.EYES]
    classes=[groups(ct[p][c:c+28]) for p,c in CORE]
    assert len(set(map(tuple,classes)))==1
    short,long=([v for v in classes[0] if len(v)==n] for n in (1,2))
    assert (len(short),len(long))==(22,3)
    sets=[short,long]
    def draw():
        return [(s,rng.sample(s,len(s))) for s in sets]
    rejected=0
    while True:
        shared=draw() if arm=='common' else None
        for p,c in CORE:
            for src,dst in shared or draw():
                for a,b in zip(src,dst):
                    for j in a:
                        ct[p][c+j]=L.EYES[p][c+b[0]]
        if all(ct[p][c-1]!=ct[p][c] and ct[p][c+27]!=ct[p][c+28] for p,c in CORE):
            break
        rejected+=1
    for p,c in CORE:
        assert groups(ct[p][c:c+28])==classes[0]
        assert Counter(ct[p])==Counter(L.EYES[p])
        assert ct[p][:c]==L.EYES[p][:c] and ct[p][c+28:]==L.EYES[p][c+28:]
        assert all(x!=y for x,y in zip(ct[p][1:],ct[p][2:]))
    return ct,rejected


def test(ct,v,alt):
    for w in positions(ct,v,39,reverse=not alt):
        rows=extract(ct,w,39)
        if supplied(rows if alt else rows[::-1],-1,alt,False)==3:
            return True
    return False


def run():
    t=Timer()
    results={}
    for arm in ('common','separate'):
        count=Counter()
        for i in range(1999):
            ct,redraws=randomize(arm,i)
            a=select(ct)[0]
            vals={v:test(ct,v,1) for v in set(a)|{CORE}}
            hit=any(vals[v] for v in a)
            audit=i<30 or hit
            if audit:
                assert all(test(ct,v,0)==k for v,k in vals.items())
            count.update(dict(n=1,redraws=redraws,selected=hit,fixed=vals[CORE],
                              same_anchor=CORE in a,empty=not a,anchors=len(a),audit=audit))
            if (i+1)%500==0:
                print(arm,i+1,t.end()['cpu'],flush=True)
        p=(count['selected']+1)/2000
        results[arm]=dict(counts=count,tail=p,adjusted=min(1.,2*p))
        print(arm,results[arm],flush=True)
        save('conditional',dict(arms=results,timing=t.end()))


if __name__=='__main__':
    cap()
    run()
