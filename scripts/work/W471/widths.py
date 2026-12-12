from structure import *
from functools import lru_cache


def maxpack(hits):
    # Maximum independent set. Split on a vertex with most remaining conflicts.
    masks=[sum(1 << (256*p+k) for p,k in legs(h)) for h in hits]
    adj=[sum(1<<j for j,b in enumerate(masks) if a&b) for a in masks]

    @lru_cache(None)
    def solve(bits):
        if not bits:
            return 0
        count,idx=max((bin(bits&a).count("1"),i) for i,a in enumerate(adj) if bits>>i&1)
        if count==1:
            return bin(bits).count("1")
        return max(1+solve(bits&~adj[idx]),solve(bits^(1<<idx)))
    ans=solve((1<<len(masks))-1)
    if len(hits)<=15:
        assert ans==packing(hits)
    return ans


def profile(rows,rep):
    raw,hits=rep.check(rows,24)
    curve=[]
    for w in range(24,35):
        full=[h for h in raw if h[-1]>=w]
        cross=[h for h in hits if h[-1]>=w]
        both=[h for h in cross if screens(rows,h)[0]>=3 and 4*screens(rows,h)[1]<=h[-1]]
        curve.append([len(full),sum(h[0]==h[2] for h in full),*score(cross),*score(both)])
    return curve,maxpack([h for h in hits if h[-1]>=30]),raw


def ranks(vals):
    cum=0
    table={}
    for v,n in sorted(Counter(vals).items(),reverse=True):
        cum+=n
        table[v]=cum
    return [table[v] for v in vals]


def main():
    start=time.monotonic()
    rep=Replay()
    rows=load_corpus()
    eye,disjoint,raw=profile(rows,rep)
    assert eye[1][0]==57 and eye[6]==[7,2,5,3,5,3] and disjoint==2
    print(eye,flush=True)
    ref=json.loads((OUT/"primary.json").read_text())["reference"]
    euler=EulerReference(rows,[set(range(24)) for row in rows])
    verify=ProtectionReplay(rows,{})
    result=dict(columns="full within cut deleted both both_deleted",eye=eye,raw=raw)
    pvals=[]
    for arm in ["N","Euler"]:
        table=[eye]
        packs=[disjoint]
        for k in range(999):
            packet=draw(rows,arm,k) if arm=="N" else euler.draw(rng(arm,k))
            if arm=="Euler":
                verify.verify(packet)
            curve,value,_=profile(packet,rep)
            if arm=="N":
                assert curve[6][:4]==ref[k][2:4]+ref[k][:2]
            table.append(curve)
            packs.append(value)
        best=[1001]*1000
        cols=[]
        for width,group in enumerate(zip(*table),24):
            rank=[ranks(col) for col in zip(*group)]
            means=[statistics.mean(col[1:]) for col in zip(*group)]
            best=[min(a,max(x,y)) for a,x,y in zip(best,rank[2],rank[3])]
            cols.append(dict(width=width,p=[r[0]/1000 for r in rank],means=means))
        pvals.extend([sum(v<=best[0] for v in best)/1000,ranks(packs)[0]/1000])
        result[arm]=dict(curve=cols,pack=Counter(packs[1:]),rank=best[0],
                         best_distribution=Counter(best[1:]))
        print(arm,pvals,Counter(packs[1:]),best[0],flush=True)
    rep.close()
    adj=[0]*4
    prev_p=0
    for j,i in enumerate(sorted(range(4),key=pvals.__getitem__)):
        prev_p=max(prev_p,min(1,(4-j)*pvals[i]))
        adj[i]=prev_p
    result.update(seconds=time.monotonic()-start,p=pvals,holm=adj)
    print(result["seconds"],adj)
    (OUT/"widths.json").write_text(json.dumps(result)+"\n")


if __name__=="__main__":
    main()
