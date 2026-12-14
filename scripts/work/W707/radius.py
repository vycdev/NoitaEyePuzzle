"""Worst allowed bin diameter and necessary nonzero difference threshold."""
import sys
from random import Random
from common import P,G,ROOT,decks,wires,run,save,zpair

sys.path.insert(0,str(ROOT/'scripts/work/W688'))
from census import cut,other_cut
from replay import pick,ii


def envelope():
    modes='exact R F Math Rndm floor T MathFloor'.split()
    widths=[]
    for j in range(82):
        low,high=P,0
        for m in modes:
            a,b=cut(81,j,m),cut(81,j+1,m)-1
            assert a==other_cut(81,j,m) and b+1==other_cut(81,j+1,m)
            for x in (a,b):
                assert pick(x,81,m)==ii.pick(x,81,m)==j
            low=min(low,a)
            high=max(high,b)
        widths.append(high-low)
    return dict(modes=modes,spreads=widths,maximum=max(widths))


def spec(p,slopes):
    back=[]
    v=1
    for a in reversed(slopes):
        v=v*pow(a,-1,p)%p
        back.append(v)
    return [p,len(slopes)+1,pow(82,-1,p)]+slopes+back


def controls():
    rng=Random(707)
    jobs=[]
    ref=[]
    for p in (89,127,167,251,409,1009):
        for i in range(24):
            slopes=[rng.randrange(1,p) for _ in range(rng.randint(1,11))] if i else [1]*6
            jobs.append(spec(p,slopes))
            possible={d%p for d in range(-p+2,p-1) if d%82==0}
            raw=[]
            mixed=[]
            for x in range(1,p):
                trace=[x]
                for a in slopes: trace.append(trace[-1]*a%p)
                raw.append(max(min(u,p-u) for u in trace))
                mixed.append(max([min(u,p-u) for u in trace if u not in possible]+[0]))
            ref.append([min(raw),raw.count(min(raw)),min(mixed),mixed.count(min(mixed))])
    got,_=run('radius',jobs)
    assert got==ref
    return len(ref)


def main():
    ctrl=controls()
    bins=envelope()
    data,_=wires()
    bank=decks()
    jobs={'additive':spec(P,[G]*11)}
    for code in ('label','D9','D'):
        B=bank[code][0] if code!='label' else None
        a,b=zpair(data,B,code,38,49)
        assert a==b
        jobs[code]=spec(P,[G*z for z in a])
    got,t=run('radius',jobs.values())
    result=dict(zip(jobs,got))
    print(ctrl,bins['maximum'],result,t)
    save('radius',dict(tiny=ctrl,bins=bins,columns=['B','signed_ties','B_with_mod','signed_ties_with_mod'],
                       minimum=result,reversed=True,seconds=t))


if __name__=='__main__': main()
