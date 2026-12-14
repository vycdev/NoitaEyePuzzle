"""Replay the region specifically requiring the option to draw the final label."""
from fractions import Fraction as F
import json
from model import S,P,M,OUT,base,save,pm,Budget,sha
from mixed_domain import extra
from outcomes import first,second,second_domain
from deal_domain import Nodes
from shared_witness import exchange,removed,reader,TABLE


def witness(pt,cut,k):
    read=reader(pt)
    last=[-1]*83
    reach=[1]
    edges=[None]
    x=TABLE
    for i in range(cut):
        j=read(83,x)
        x=x*1407677000%P
        last[j]=i
        order=sorted(range(83),key=last.__getitem__)
        nxt=0
        row=[]
        for z,h in [(2,order[0]),(1,order[2]),(0,order[2])]:
            u=last[order[z]]
            if u>=0:
                nxt|=reach[u]<<1
                row.append((u,h,int(z!=0)))
        reach.append(nxt)
        edges.append(row)
    pos=cut
    starts=[]
    for i in range(k,0,-1):
        assert reach[pos]>>i&1
        pos,h,f=next((v,h,f) for v,h,f in edges[pos] if reach[v]>>(i-1)&1)
        starts.append((pos,h,f))
    assert pos==0 and any(f==0 for _,_,f in starts)
    seed=x
    lengths=[]
    raw=[]
    for pos,h,f in starts:
        y,d,order=base.forward(x,83,pt,f,h)
        seen={h}
        row=[]
        for j in range(d):
            assert len(seen)<83-f
            x=pm(x)
            v=read(83,x)
            if v not in seen:
                seen.add(v)
                row.append(v)
        if f:
            u,=set(range(83))-seen
            row.append(u)
        assert row==order and y==x==TABLE*pow(M,-pos,P)%P
        lengths.append(d)
        raw.append(bytes(v-(v>h) for v in row))
    assert x==TABLE and sum(lengths)==cut
    y,perm,_=exchange(pt,x,30,1)
    assert y==S and removed(pt,x,30,1)==(y,perm)
    z,deck,js=exchange(pt,y,83,0)
    assert removed(pt,y,83,0)==(z,deck)
    assert deck[74:]==base.check_deal()['c0']
    return dict(pt=list(map(str,pt)),k=k,seed=seed,holds=[h for _,h,f in starts],lengths=lengths,
        force=[f for _,h,f in starts],rank_sha256=sha(b''.join(raw)),
        shuffle_sha256=sha(bytes(perm)),deal_sha256=sha(bytes(deck)),
        differences=[i+1 for i,(l,r) in enumerate(zip(js,base.deal(S)[1])) if l!=r])


def run():
    b=Nodes()
    new=[]
    for alt in (False,True):
        stats,rows=extra(alt)
        assert all(k==31 for k,v,l,r in rows)
        new.append([(v,l,r) for k,v,l,r in rows])
    counts,points=first(new[0],b)
    assert second(new[1],second_domain(b),b)==counts
    examples=[]
    for key,pt in points.items():
        def inside(v):
            u,w=pt
            z=[(d-a)*(w-c)-(e-c)*(u-a) for (a,c),(d,e) in zip(v,v[1:]+v[:1])]
            return min(z)>=0 or max(z)<=0
        d=next(l for v,l,r in new[0] if inside(v))
        e=witness(pt,d,31)
        assert e['shuffle_sha256']==sha(key[0]) and e['deal_sha256']==sha(key[1])
        examples.append(e)
    prior=json.loads((OUT/'outcomes.json').read_text())['cases'][0]['examples']
    pairs={(e['shuffle_sha256'],e['deal_sha256']) for e in prior+examples}
    report=dict(additional_shapes=len(new[0]),extra_outcome_pairs=len(counts),
        shuffles=len({x for x,y in pairs}),decks=len({y for x,y in pairs}),pairs=len(pairs),
        earliest=sorted({min(e['differences'],default=0) for e in examples}),time=b.report())
    print(report)
    save('mixed_witness',dict(**report,examples=examples))


if __name__=='__main__':
    run()
