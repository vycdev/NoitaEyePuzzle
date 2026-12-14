from check import *


def line(B,A,packet,stop=0):
    return ' '.join(map(str,[len(B),A,len(packet),stop]+B+[x for p in packet for x in [len(p)]+list(p)]))


def enumerate_width(B,A,L):
    n=len(B);yes=set()
    for bank in combinations(range(n),A):
        for h in bank:
            for a,b in combinations(range(1,n//2+1),2):
                speeds=[a,b,n-a,n-b]
                def emit(word,live,speed):
                    for r in bank:
                        x=word+(live[r],)
                        if len(x)==L:yes.add(x)
                        else:
                            for d in speeds if r==h else [speed]:
                                emit(x,live[d:]+live[:d],d)
                for d in speeds:emit((),B,d)
    return yes


def controls():
    sm=[];rng=random.Random(741)
    for n,A,L in [(5,2,6),(7,2,5),(7,3,4)]:
        deck=list(range(n));rng.shuffle(deck)
        yes=enumerate_width(deck,A,L)
        ms=list(product(range(n),repeat=L))
        trials,t=run('width',[line(deck,A,ms)])
        for p,row in zip(ms,trials[0]):
            assert row[0]==row[1]==int(p in yes),(deck,p,row)
        sm.append([n,A,L,len(ms),len(yes),t])
    lines=[]
    for alpha,book in zip(ALPH,texts()):
        for deck in DECKS.values():
            # Contiguous bank. All four speeds are unsafe.
            d1,d2=rng.sample(range(1,20),2)
            steps=[d1,-d1,d2,-d2]
            for L in plants.LENS['c1']:
                text='  '+excerpt(book,L-3,rng)+' '
                live=deck[:];out=[];j=0
                for c in text:
                    out.append(live[alpha.index(c)])
                    if c==' ':j+=1
                    d=steps[j%4]
                    live=live[d:]+live[:d]
                assert j>=4
                lines.append(line(deck,len(alpha),[out]))
    stats,t=run('width',lines)
    assert all(r[0]==[1,1] for r in stats)
    return dict(tiny=sm,plants=len(lines),maxnodes=[max(r[-1][j] for r in stats) for j in range(4)],times=t)


def go():
    checks=controls()
    print(checks,flush=True)
    data=eyes()
    order=[4]+[i for i in range(9) if i!=4]
    tags=[];lines=[]
    for (name,B),f in product(DECKS.items(),(1,3)):
        tags.append([name,f])
        lines.append(line(B,37,[data[i][f:] for i in order],1))
    rows,t=run('width',lines)
    print(rows,t)
    (OUT/'width.json').write_text(json.dumps(dict(checks=checks,tags=tags,rows=rows,times=t))+'\n')


if __name__=='__main__':go()
