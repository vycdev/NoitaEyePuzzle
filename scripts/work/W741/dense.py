from check import *
from supports import enumerate_supports,orbit
from collections import Counter


def line(B,A,supports,ms,stop=0):
    return ' '.join(map(str,[len(B),A,len(ms),len(supports),stop]+B+
           [x for s in supports for x in [len(s)]+list(s)]+
           [x for m in ms for x in [len(m)]+list(m)]))


def brute(B,A,L):
    n=len(B);accepted=set();seen=set()
    for bank in combinations(range(n),A):
        safe=[d for d in range(1,n) if all((t+d)%n not in bank for t in bank)]
        for ds in product(safe,repeat=L-1):
            changes=[i for i in range(1,L-1) if ds[i-1]!=ds[i]]
            if any(b==a+1 for a,b in zip(changes,changes[1:])):continue
            seen.add(tuple(sorted(set(min(d,n-d) for d in ds))))
            live=B;rows=[]
            for d in ds+(1,):
                rows.append([live[t] for t in bank])
                live=live[d:]+live[:d]
            accepted.update(product(*rows))
    return accepted,seen


def controls(options):
    rng=random.Random(741)
    sm=[]
    for n,A,L in [(5,2,6),(7,3,5),(11,5,4),(13,5,4)]:
        deck=list(range(n));rng.shuffle(deck)
        supports=enumerate_supports(n,A)
        yes,seen=brute(deck,A,L)
        assert not seen-set(supports)
        ms=list(product(range(n),repeat=L))
        trials,t=run('dense',[line(deck,A,supports,ms)])
        for p,row in zip(ms,trials[0]):
            assert row[0]==row[1]==int(p in yes),(deck,p,row)
        sm.append([n,A,L,len(ms),len(yes),t])
    print(sm,flush=True)
    lines=[];randoms=[]
    for alpha,book in zip(ALPH,texts()):
        for deck in DECKS.values():
            # Read at even slots on a scaled deck. Choose changes at both
            # spaces and arbitrary internal positions, with minimum spacing 2.
            factor=rng.randrange(1,83)
            slots=[2*i*factor%83 for i in range(37)]
            rng.shuffle(slots)
            for L in plants.LENS['c1']:
                text=excerpt(book,L,rng)
                live=deck[:];out=[];last=-2
                d=factor
                for i,c in enumerate(text):
                    out.append(live[slots[alpha.index(c)]])
                    if i-last>=2 and (c==' ' or rng.random()<.25):
                        d=rng.choice([1,-1,3,-3,5,-5,7,-7,9,-9])*factor%83
                        last=i
                    live=live[d:]+live[:d]
                lines.append(line(deck,37,options,[out]))
                r=[rng.randrange(83)]
                for _ in out[1:]:
                    x=rng.randrange(82)
                    r.append(x+(x>=r[-1]))
                if L==136:randoms.append(line(deck,37,options,[r]))
    stats,t=run('dense',lines)
    print('plants',Counter(tuple(r[0]) for r in stats),t,flush=True)
    print('maxima',[max(r[-1][j] for r in stats) for j in range(6)],flush=True)
    neg,tn=run('dense',randoms)
    print('random',neg,tn,flush=True)
    return dict(tiny=sm,plants=stats,times=t,neg=neg,negative_time=tn)


def go():
    options=enumerate_supports()
    print(Counter(map(len,options)),flush=True)
    checks=controls(options)
    (OUT/'dense_controls.json').write_text(json.dumps(checks)+'\n')
    # This is the original, synthetic-only cost diagnostic. The full
    # finite-state traversal uses the graph catalog in channel.py.
    assert all(0 not in r[0] for r in checks['plants'])


if __name__=='__main__':go()
