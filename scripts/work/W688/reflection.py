"""Explain the effect of stored-scale rounding on six-card reflection symmetry."""
import json
from replay import A,P,S,ii,checked,pick,save,R
from census import cut,other_cut

EXACT={'R':'exact','T':'floor'}


def exceptional(law):
    out=set()
    for t,i in enumerate(range(82,76,-1)):
        for j in range(1,i+1):
            lo,hi=sorted([cut(i,j,law),other_cut(i,j,EXACT[law])])
            for s in range(lo,hi):
                assert ii.pick(s,i,law)!=ii.pick(s,i,EXACT[law])
                first=s*pow(A,-t,P)%P
                out.add(first)
    return out


def evaluate(x,y,aa,bb):
    rows=[]
    for first,l in [(x,aa),(y,bb)]:
        seed=ii.reverse(first)
        z=checked(seed,83,6,l)
        rows.append(dict(start=seed,law=l,draws=z['draws'],cards=z['deck'][-6:][::-1]))
    a,b=rows
    equal=a['cards']==b['cards']
    assert equal==([j for s,j in a['draws']]==[j for s,j in b['draws']])
    return equal,rows


def increments(d,a,b,exceptions):
    possible=exceptions[a]|{v-d for v in exceptions[b]}
    cells=[]
    net=0
    tested=0
    for x in sorted(possible):
        if not 0<x<x+d<P:
            continue
        tested+=1
        exact,old=evaluate(x,x+d,EXACT[a],EXACT[b])
        actual,new=evaluate(x,x+d,a,b)
        assert exact==evaluate(P-x-d,P-x,EXACT[b],EXACT[a])[0]
        if exact!=actual:
            net+=int(actual)-int(exact)
            cells.append(dict(gained=actual,exact=old,source=new))
    return dict(d=d,laws=[a,b],examined=tested,actual_minus_exact=net,changes=cells)


def main():
    exceptions={a:exceptional(a) for a in EXACT}
    # All d surviving the necessary test, independently listed in sharp.json.
    ds=json.loads((R/'sharp.json').read_text())['possible']
    out=[]
    for d in ds:
        for a,b in [('R','T'),('T','R')]:
            z=increments(d,a,b,exceptions)
            print(d,a,b,z['examined'],z['actual_minus_exact'],len(z['changes']),flush=True)
            out.append(z)
    mirrored={}
    for law in ('R','T','exact','floor'):
        a,b=[checked(x,83,82,law)['draws'] for x in (S,P-S)]
        mirrored[law]=[k+1 for k,((x,u),(y,v)) in enumerate(zip(a,b)) if u+v!=82-k]
    save('reflection.json',dict(six_exception_counts={a:len(x) for a,x in exceptions.items()},
                               differences=out,mirror_failures_at_S=mirrored))


if __name__=='__main__':
    main()
