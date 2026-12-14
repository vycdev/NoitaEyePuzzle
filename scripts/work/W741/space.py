from check import *
from width import line


exe='timing' if 'timing' in sys.argv else 'space'


def brute(B,A,L):
    n=len(B);accepted=set();old=set()
    for k in range(A,n//2+1):
        for bank in combinations(range(n),k):
            safe=[d for d in range(1,n) if all((t+d)%n not in bank for t in bank)]
            for h in bank:
                def encrypt(word,deck,step,last,standard):
                    for x in bank:
                        if last and x==h:continue
                        c=word+(deck[x],)
                        if len(c)==L:
                            accepted.add(c)
                            if standard:old.add(c)
                        elif x==h:
                            for b,d in product(safe,repeat=2):
                                if exe=='timing' and b not in (step,d):continue
                                encrypt(c,deck[b:]+deck[:b],d,True,standard and b==d)
                        else:
                            encrypt(c,deck[step:]+deck[:step],step,False,standard)
                for d in safe:encrypt((),B,d,True,True)
    return accepted,old


def controls():
    sm=[];rng=random.Random(741)
    for n,A,L in [(5,2,6),(7,3,5),(7,2,5),(11,4,4)]:
        deck=list(range(n));rng.shuffle(deck)
        yes,base=brute(deck,A,L)
        ms=list(product(range(n),repeat=L))
        trials,t=run(exe,[line(deck,A,ms)])
        for p,row in zip(ms,trials[0]):
            assert row[0]==row[1]==int(p in yes),(deck,p,row)
        sm.append([n,A,L,len(ms),len(yes),len(yes-base),t])
    print(sm,flush=True)
    lines=[];randoms=[]
    assert sum(x[5] for x in sm)>0
    for alpha,book in zip(ALPH,texts()):
        for deck in DECKS.values():
            # Exercise all space timings in each payload, mixing both signs.
            slots=[2*i for i in range(len(alpha))]
            rng.shuffle(slots)
            for L in plants.LENS['c1']:
                text=excerpt(book,L,rng)
                live=deck[:];out=[];d=1;j=0
                for c in text:
                    out.append(live[slots[alpha.index(c)]])
                    b=d
                    if c==' ':
                        d=-d
                        b=[b,d,3 if exe=='space' else b][j%3]
                        j+=1
                    live=live[b:]+live[:b]
                assert j>=3
                lines.append(line(deck,27,[out]))
                r=[rng.randrange(83)]
                for _ in out[1:]:
                    x=rng.randrange(82)
                    r.append(x+(x>=r[-1]))
                if L==136:randoms.append(line(deck,27,[r]))
    stats,t=run(exe,lines)
    print('maxima',[max(r[-1][j] for r in stats) for j in range(6)],t,flush=True)
    neg,tn=run(exe,randoms)
    print(neg,tn,flush=True)
    return dict(tiny=sm,plants=stats,times=t,neg=neg,negative_time=tn)


def go():
    checks=controls()
    (OUT/(exe+'_controls.json')).write_text(json.dumps(checks)+'\n')
    if not all(r[0]==[1,1] for r in checks['plants']):
        print('Incomplete control. Eye test skipped.')
        return
    data=eyes()
    order=[4]+[i for i in range(9) if i!=4]
    tags=[];lines=[]
    for (name,B),f in product(DECKS.items(),(1,3)):
        tags.append([name,f])
        lines.append(line(B,27,[data[i][f:] for i in order],1))
    rows,t=run(exe,lines)
    print(rows,t)
    (OUT/(exe+'.json')).write_text(json.dumps(dict(tags=tags,rows=rows,times=t))+'\n')


if __name__=='__main__':go()
