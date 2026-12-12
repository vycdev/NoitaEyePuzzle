"""One-way deletion controls with unchanged bound locations."""
import json,itertools,time
from collections import Counter
from fractions import Fraction
import screen as s
import replay as r
from profiles import convolve


def place(b,sides,arm,i):
    g=s.rng(arm,i)
    z={p:v[:] for p,v in b.items()}
    for k in ['P04R','P08R']:
        legs,f,h=sides[k]
        inv={v:u for u,v in f.items()}
        seqs=s.filters(b,sides[k])
        palette=set(h)
        for (p,idx),seq,d in zip(legs,seqs,[f,h]):
            for ls,a,c in sides.values():
                for (q,ix),m in zip(ls,[a,c]):
                    for j,v in seq:
                        if q==p and j in ix:
                            palette.intersection_update(d[t] for t in d if (t in m)==(b[p][j] in m))
        while True:
            vals=g.sample(sorted(palette),7)
            x=vals[:6]
            y=x[:]
            y.pop(1 if arm=='edge' else 2)
            if k=='P08R': y.append(vals[6])
            if arm=='scrambled':
                g.shuffle(x)
                g.shuffle(y)
            for (p,idx),seq,ls,d in zip(legs,seqs,[x,y],[inv,h]):
                assert len(seq)==len(ls)
                for (j,v),t in zip(seq,ls): z[p][j]=d[t]
            if all(s.legal(z[p]) for p,idx in legs): break
    for side in sides.values():
        for x,y in zip(s.filters(b,side),s.filters(z,side)):
            assert [i for i,v in x]==[i for i,v in y]
    return z


def relative(extra):
    # Rename common symbols in first-leg order and vary only the position of its private symbol.
    hist=Counter()
    for pos in range(6):
        x=list(range(5))
        x.insert(pos,7)
        for y in itertools.permutations(range(5+extra)):
            l,d=r.dp(x,y)
            hist[l-d]+=1
    return hist


if __name__=='__main__':
    start=time.monotonic()
    b=s.inputs()
    free,sides,dup=s.design(b)
    _,cfg=r.geometry(b,20)
    hist=convolve(relative(0),relative(1))
    out={'exact':hist}
    for arm in ['middle','edge','scrambled']:
        rows=[]
        for i in range(24):
            z=place(b,sides,arm,i)
            row=s.test(z,free,sides,f'{arm}|{i}|')
            assert r.replay_total(z,cfg)==row['gains']
            if arm!='scrambled':
                for k,v in row['gains'].items():
                    assert r.brute(*r.tokens(z,cfg[k]))[:2]==(5,3 if arm=='middle' else 4)
            row['exact_order']=str(Fraction(sum(v for k,v in hist.items() if k>=row['obs']),sum(hist.values())))
            rows.append(row)
        out[arm]=rows
        print(arm,sum(t['hit'] for t in rows),Counter(t['exact_order'] for t in rows),time.monotonic()-start,flush=True)
    (s.OUT/'deletion.json').write_text(json.dumps(out,indent=1)+'\n')
