"""Positive covers only. Re-solve a fractional problem on residual cards."""
from common import core,eyes,save,FRAMES,perf_counter,Random
from origins import scan,members
from price import lp
from tight import check
from covers import size


def construct(z,q,n=83,cap=10000):
    calls=0
    rng=Random(734)
    def trial(unused,k,rows):
        nonlocal calls
        calls+=1
        if not unused:
            return [] if not k else None
        if not k or size(unused)<k or calls>=cap:
            return None
        labels=members(unused)
        cols={x:1<<j for j,x in enumerate(labels)}
        back={sum(cols[i] for i in members(g)):g for g in rows}
        info,_,v=lp(len(labels),back)
        if info['floor']>k:
            return None
        if not info['fractional']:
            out=[back[g] for g,r in v.items() if r>.5]
            # Splitting a group into singletons is always possible.
            gap=k-len(out)
            split={0:[]}
            for g in out:
                a=size(g)-1
                for d in list(split):
                    if d+a<=gap:
                        split.setdefault(d+a,split[d]+[g])
            if gap in split:
                return [g for g in out if g not in split[gap]]+[
                    1<<u for g in split[gap] for u in members(g)]
        ranked=sorted(((r+rng.random()*.001,back[g]) for g,r in v.items() if r>1.e-6),
                      reverse=True)
        for _,g in ranked[:4]:
            if calls>=cap:
                break
            tail=trial(unused^g,k-1,[w for w in rows if not w&g])
            if tail is not None:
                return [g]+tail
        return None
    witness=trial((1<<n)-1,q,sorted(z))
    return calls,witness


def threshold():
    start=perf_counter()
    d={}
    for c in FRAMES:
        entry=d[str(c)]={}
        f=core.frame(eyes(),c)
        for t,h,targets in [(4,83,[28,30]),(5,4,[27])]:
            r,z=scan(0,83,f,t,h)
            assert not r['capped']
            entry[f'd{t}']=r
            for q in targets:
                nodes,found=construct(z,q)
                a=dict(nodes=nodes,success=found is not None)
                if found is not None:
                    a.update(check(f,z,found,q))
                entry[str(q)]=a
                print(c,t,q,a,flush=True)
                save('threshold',d)
    d['seconds']=round(perf_counter()-start,6)
    save('threshold',d)


if __name__=='__main__':
    threshold()
