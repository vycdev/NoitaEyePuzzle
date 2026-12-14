"""Brute-force the relaxed window language. Positive return lengths are failures,
negative lengths accepted suffixes. Zero means cap, no claim on remainder."""
from check import *
import itertools


def line(deck,ms):
    return ' '.join(map(str,[len(deck),len(ms)]+deck+[x for p in ms for x in [len(p)]+list(p)]))


def accepted(deck,L):
    n=len(deck)
    yes=set()
    for h in range(n):
        sites=[i for i in range(n) if i!=h]
        for j in range(1,n//2+1):
            for bank in combinations(sites,j):
                speeds=[d for d in range(1,n) if all((t+d)%n not in bank for t in bank)]
                def generate(word,live,speed,sep):
                    for r in bank+(h,):
                        if r==h and sep:continue
                        c=word+(live[r],)
                        yes.add(c)
                        if len(c)<L:
                            for d in speeds if r==h else [speed]:
                                generate(c,live[d:]+live[:d],d,r==h)
                for d in speeds:generate((),deck,d,False)
    return yes


def expected(w,yes):
    out=[]
    while w:
        for i in range(1,len(w)+1):
            if w[:i] not in yes:
                out.append(i)
                w=w[i:]
                break
        else:return out+[-len(w)]
    return out


def checks():
    rng=random.Random(741)
    sm=[]
    for n,L in [(3,6),(5,7),(7,4)]:
        deck=list(range(n));rng.shuffle(deck)
        yes=accepted(deck,L)
        ms=list(product(range(n),repeat=L))
        trials,t=run('windows',[line(deck,ms)])
        for p,row in zip(ms,trials[0]):
            assert row==expected(p,yes),(deck,p,row,expected(p,yes))
        fails=sum(p not in yes for p in ms)
        sm.append([n,L,len(ms),fails,t])
    assert sum(x[3] for x in sm)>0
    plants1=[]
    for alpha,book in zip(ALPH,texts()):
        for deck,f in product(DECKS.values(),(1,3)):
            packet,_,_=plant(book,alpha,deck,f,len(alpha),rng)
            # Known plants already fit the stronger condition.
            plants1.append(line(deck,packet))
    res,t=run('windows',plants1)
    assert all(len(s)==1 and s[0]<0 for item in res for s in item[:-1])
    return dict(tiny=sm,plants=len(plants1),maxnodes=[max(item[-1][i] for item in res) for i in range(4)],times=t)


def go():
    checks1=checks()
    print(checks1,flush=True)
    data=eyes()
    tags=[];lines=[]
    for (name,B),f in product(DECKS.items(),(1,3)):
        tags.append([name,f])
        lines.append(line(B,[p[f:] for p in data]))
    rows,t=run('windows',lines)
    print(rows,t)
    (OUT/'windows.json').write_text(json.dumps(dict(checks=checks1,tags=tags,rows=rows,times=t))+'\n')


if __name__=='__main__':go()
