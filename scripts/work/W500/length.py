"""Secondary conditional null and continuation sensitivity."""
import json, time
import screen, replay


def score(ps,bs,starts):
    rows=screen.scan(ps,bs,starts)
    return [min(r[k] for r in rows if r[k] is not None) for k in (5,6)]


def independent(ps,bs,starts):
    out=[]
    for end in [-2,-1]:
        out.append(min(len(replay.edges(s[:cut[end]])^replay.edges(b[j:j+cut[end]]))
                       for s,cut in ps for name,b in bs.items() for j in starts[name]
                       if j+cut[end]<=len(b)))
    return out


def main():
    t=time.monotonic()
    lines=screen.source()
    ps=[screen.project(lines,a) for a in range(2)]
    bs,starts=screen.eyes()
    target=score(ps,bs,starts)
    assert target==independent(ps,*replay.physical())
    sims=[]
    for i in range(999):
        r=screen.rng('length',i)
        other=replay.randomizer('length',i)
        draws=0
        while True:
            draws+=1
            w=sum(lines[1:-2],[])
            r.shuffle(w)
            w2=replay.perm(sum(lines[1:12],[]),other)
            assert w==w2
            q=[screen.project([lines[0],w,*lines[-2:]],a) for a in range(2)]
            check=[replay.spell([lines[0],w2,*lines[-2:]],a) for a in range(2)]
            assert check==list(map(list,q))
            if all(x[1][-2:]==y[1][-2:] for x,y in zip(ps,q)):
                break
        pair=score(q,bs,starts)
        assert independent(check,bs,starts)==pair
        packet=screen.shuffle(bs,i)
        n=score(ps,packet,starts)
        assert independent(ps,packet,starts)==n
        sims.append([*pair,n[1],draws])
    tails=[(1+sum(row[k]<=v for row in sims))/1000 for k,v in enumerate(target+[target[-1]])]
    adjust=[min(1,max((3-i)*v for i,v in enumerate(sorted(tails)) if v<=p)) for p in tails]
    record=dict(observed=target,simulations=sims,p=tails,holm=adjust)
    (screen.OUT/'length.json').write_text(json.dumps(record)+'\n')
    print(target,tails,adjust,sum(row[-1] for row in sims),time.monotonic()-t)


if __name__=='__main__':
    main()
