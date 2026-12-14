"""One-magnitude positive controls for the unmarked boundary checks."""
from check import *


def query1(deck,A,p):
    return ' '.join(map(str,[len(deck),A,0,1,0]+deck+[len(p)]+p))


def tiny(n,A,L,deck,spacing):
    yes=set()
    for k in range(A,(A if spacing else n//2)+1):
        for bank in combinations(range(n),k):
            for d in range(1,n//2+1):
                if any((t+d)%n in bank for t in bank):continue
                for ds in product((d,-d),repeat=L-1):
                    if spacing and any(x!=y and y!=z for x,y,z in zip(ds,ds[1:],ds[2:])):continue
                    live=deck;rows=[]
                    for step in ds+(1,):
                        rows.append([live[t] for t in bank])
                        live=live[step:]+live[:step]
                    yes.update(product(*rows))
    return yes


def test(exe):
    spacing=exe=='channel'
    rng=random.Random(741)
    sm=[]
    for n,A,L in [(5,2,6),(7,3,5),(11,4,4)]:
        deck=list(range(n));rng.shuffle(deck)
        yes=tiny(n,A,L,deck,spacing)
        ms=list(product(range(n),repeat=L))
        trials,t=run(exe,[query1(deck,A,list(p)) for p in ms])
        for p,row in zip(ms,trials):
            assert row[0][0]==row[0][1]==int(p in yes),(deck,p,row)
        sm.append([n,A,L,len(ms),len(yes),t])
    print(exe,sm,flush=True)
    lines=[]
    for alpha,book in zip(ALPH,texts()):
        for deck in DECKS.values():
            for n in plants.LENS['c1']:
                gaps=[2]*37
                for i in range(9):gaps[rng.randrange(37)]+=1
                factor=rng.randrange(1,42)
                slots=[(sum(gaps[:i])*factor)%83 for i in range(37)]
                rng.shuffle(slots)
                assert all((s+factor)%83 not in slots for s in slots)
                text=excerpt(book,n,rng)
                d=factor
                live=deck[:];out=[];last=-2
                for i,c in enumerate(text):
                    out.append(live[slots[alpha.index(c)]])
                    if (not spacing or i-last>1) and rng.random()<.5:
                        d=-d;last=i
                    live=live[d:]+live[:d]
                lines.append(query1(deck,37,out))
    stats,t=run(exe,lines)
    print(exe,t,[s[0] for s in stats if s[0][:2]!=[1,1]],flush=True)
    assert all(0 not in s[0][:2] for s in stats)
    return dict(tiny=sm,plants=stats,times=t)


if __name__=='__main__':
    data={name:test(name) for name in ('channel','free')}
    (OUT/'single.json').write_text(json.dumps(data)+'\n')
