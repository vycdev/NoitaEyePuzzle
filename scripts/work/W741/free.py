from check import *
from channel import line


def brute(B,A,L):
    n=len(B);accepted=set()
    for k in range(A,n//2+1):
        for bank in combinations(range(n),k):
            safe=[d for d in range(1,n) if all((t+d)%n not in bank for t in bank)]
            for ds in product(safe,repeat=L-1):
                live=B;rows=[]
                for d in ds+(1,):
                    rows.append([live[t] for t in bank])
                    live=live[d:]+live[:d]
                accepted.update(product(*rows))
    return accepted


def controls():
    sm=[];rng=random.Random(741)
    for n,A,L in [(5,2,6),(7,3,5),(11,5,4),(13,5,4)]:
        deck=list(range(n));rng.shuffle(deck)
        yes=brute(deck,A,L)
        ms=list(product(range(n),repeat=L))
        trials,t=run('free',[line(deck,A,None,ms)])
        for p,row in zip(ms,trials[0]):
            assert row[0]==row[1]==int(p in yes),(deck,p,row)
        sm.append([n,A,L,len(ms),len(yes),t])
    print(sm,flush=True)
    lines=[];randoms=[]
    for alpha,book in zip(ALPH,texts()):
        for deck in DECKS.values():
            factor=rng.randrange(1,83)
            slots=[2*i*factor%83 for i in range(37)]
            rng.shuffle(slots)
            for i,L in enumerate(plants.LENS['c1']):
                text=excerpt(book,L,rng)
                live=deck[:];out=[]
                for c in text:
                    out.append(live[slots[alpha.index(c)]])
                    d=rng.choice([1,-1,3,-3,5,-5,7,-7,9,-9] if i%2 else [1,-1])*factor%83
                    live=live[d:]+live[:d]
                lines.append(line(deck,37,None,[out]))
                r=[rng.randrange(83)]
                for _ in out[1:]:
                    x=rng.randrange(82)
                    r.append(x+(x>=r[-1]))
                if L==136:randoms.append(line(deck,37,None,[r]))
    stats,t=run('free',lines)
    neg,tn=run('free',randoms)
    print('maxima',[max(r[-1][j] for r in stats) for j in range(6)],neg,flush=True)
    return dict(tiny=sm,plants=stats,times=t,neg=neg,negative_time=tn)


def go():
    checks=controls()
    (OUT/'free_controls.json').write_text(json.dumps(checks)+'\n')
    assert all(r[0][:2]==[1,1] for r in checks['plants'])
    data=eyes()
    order=[4]+[i for i in range(9) if i!=4]
    tags=[];lines=[]
    for (name,B),f in product(DECKS.items(),(1,3)):
        tags.append([name,f])
        lines.append(line(B,37,None,[data[i][f:] for i in order],1))
    rows,t=run('free',lines)
    print(rows,t)
    (OUT/'free.json').write_text(json.dumps(dict(tags=tags,rows=rows,times=t))+'\n')


if __name__=='__main__':go()
