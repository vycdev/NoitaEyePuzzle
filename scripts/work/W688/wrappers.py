"""Follow-up 8. Poro as::Math and Rndm wrappers in both utility snapshots."""
import time
from replay import A,P,S,STOP,SETUP,eyes,ii,save,digest,checked,f32,pick
from future import index
from census import head,back,cut,other_cut


def run(rule):
    ref='floor' if rule=='MathFloor' else 'exact'
    assert f32(.9999999)==1-2**-23
    rows=[]
    seeds=[1,P-1]
    for j in (1,33,82):
        t=cut(82,j,rule)
        seeds.extend(x*pow(A,-1,P)%P for x in (t-1,t))
    for s in [None]+seeds:
        target=eyes() if s is None else ii.pop(s,83,9,rule)[1][74:]
        counts,hits=head(target,rule)
        assert hits==back(target,rule)
        assert s is None or s in hits
        for z in hits:
            assert checked(z,83,83,rule)['deck'][74:]==target
        rows.append(dict(plant=s,counts=counts,hits=hits))
    direct={str(k):checked(S,83,k,rule) for k in STOP}
    setup=[]
    for n,k in SETUP:
        y=S*pow(A,-k,P)%P
        d=checked(y,n,k,rule)
        assert d['stop']==S
        setup.append(dict(arg=y,n=n,k=k,digest=digest(d)))
    print(rule,rows[0],direct['83']['deck'][74:],flush=True)
    total=0
    changed=0
    first=None
    for i in range(1,83):
        for j in range(1,i+1):
            t=cut(i,j,rule)
            assert t==other_cut(i,j,rule)
            u=other_cut(i,j,ref)
            if t==u:
                continue
            changed+=1
            for x in range(min(t,u),max(t,u)):
                v=pick(x,i,rule)
                assert v==ii.pick(x,i,rule)!=ii.pick(x,i,ref)
                total+=1
                e=index(x) or (P-1)
                if first is None or e<first[0]:
                    first=[e,i+1,x,v,ii.pick(x,i,ref)]
    # Independently check all possible widths at all earlier draws.
    bins=[(i,[cut(i,j,rule) for j in range(1,i+1)],
               [cut(i,j,ref) for j in range(1,i+1)]) for i in range(1,83)]
    from bisect import bisect_right
    x=S
    for k in range(1,first[0]+1):
        x=ii.advance(x)
        changes=[i+1 for i,a,b in bins if bisect_right(a,x)!=bisect_right(b,x)]
        assert bool(changes)==(k==first[0])
    assert x==first[2] and min(changes)==first[1]
    print(rule,total,first,flush=True)
    return dict(rule=rule,ref=ref,checks=rows,setup=setup,direct=direct,shifted_cuts=changed,
                changed_pairs=total,first=first,first_widths=changes)


if __name__=='__main__':
    start=time.monotonic()
    report=[run(q) for q in ['Math','Rndm','MathFloor']]
    save('wrappers.json',dict(runs=report,elapsed_s=time.monotonic()-start))
