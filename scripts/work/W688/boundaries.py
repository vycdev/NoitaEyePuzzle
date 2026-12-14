"""Measure exact disagreement sets, then transport them to the deal's input."""
import collections
import hashlib
import time
from replay import A,P,S,STOP,checked,more,deal,pick,save,digest,ii
from census import cut,other_cut


def bins(rule,base):
    differences=collections.defaultdict(list)
    changed=collections.Counter()
    checks=0
    witnesses=[]
    for i in range(1,83):
        for j in range(1,i+1):
            t=cut(i,j,rule)
            u=other_cut(i,j,rule)
            assert t==u
            v=cut(i,j,base)
            assert v==other_cut(i,j,base)
            assert v==(((2*j-1)*P+2*i-1)//(2*i) if base=='exact' else (j*P+i)//(i+1))
            for z in {v-1,v,t-1,t}:
                arg=z*pow(A,-1,P)%P
                assert ii.advance(arg)==z
                for m,edge in ((rule,t),(base,v)):
                    assert pick(z,i,m)==ii.pick(z,i,m)==j-int(z<edge)
                    checks+=1
                if z in (t,t-1):
                    # Every bin edge also gets a physical array and subsequent draws.
                    checked(arg,i+1,i+1,rule)
            if t!=v:
                changed[t-v]+=1
                for z in range(min(t,v),max(t,v)):
                    assert pick(z,i,rule)!=pick(z,i,base)
                    assert ii.pick(z,i,rule)!=ii.pick(z,i,base)
                    initial=(z*pow(A,-(83-i),P))%P
                    differences[initial].append((i,z))
                    if len(witnesses)<4:
                        witnesses.append(dict(i=i,post=z,source=pick(z,i,rule),ref=pick(z,i,base),
                                              predeal=initial))
    print(rule,'cut shifts',sum(changed.values()),len(differences),checks,flush=True)
    stats=collections.Counter()
    shown={}
    audit=hashlib.sha256()
    for seed,where in sorted(differences.items()):
        s,d,h=deal(seed,83,83,rule)
        b,e,g=deal(seed,83,83,base)
        assert s==b
        assert (s,d,h)==ii.pop(seed,83,83,rule)
        assert (b,e,g)==ii.pop(seed,83,83,base)
        assert [(82-k,x[0]) for k,(x,y) in enumerate(zip(h,g)) if x!=y]==where[::-1]
        assert more(s,82,rule)==ii.more(s,82,rule)
        assert more(b,82,base)==ii.more(b,82,base)
        kind='tail_changes' if d[74:]!=e[74:] else ('only_head' if d!=e else 'identical')
        assert (kind=='tail_changes')==any(i>=74 for i,z in where)
        stats[kind]+=1
        stats['index_disagreements']+=len(where)
        if len(where)>1:
            stats['multiple']+=1
        if kind not in shown:
            shown[kind]=dict(seed=seed,where=where,source=d,reference=e)
        audit.update(f'{seed} '.encode()+bytes(d)+bytes(e))
    assert S not in differences
    return dict(adapter=rule,ref=base,thresholds=3403,edge_checks=checks,shift_hist=dict(changed),
                cases=len(differences),witnesses=witnesses,counts=dict(stats),examples=shown,
                exceptional_decks_sha256=audit.hexdigest())


if __name__=='__main__':
    a=time.monotonic()
    runs=[]
    for x,y in [('R','exact'),('T','floor'),('F','exact')]:
        runs.append(bins(x,y))
        print(x,runs[-1]['counts'],time.monotonic()-a,flush=True)
    save('boundary.json',dict(runs=runs,elapsed_s=time.monotonic()-a))
