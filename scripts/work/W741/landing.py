from check import *
from windows import expected,line,accepted


def tiny_land(deck,L,protect=False,universal=False):
    n=len(deck)
    yes=set()
    for h in range(n):
        sites=[i for i in range(n) if i!=h]
        for j in range(1,n):
            for bank in combinations(sites,j):
                cells=bank+(h,) if protect else bank
                speeds=[d for d in range(1,n) if not universal or all((x-d)%n not in cells for x in cells)]
                def generate(word,live,speed,sep):
                    for r in bank+(h,):
                        if r==h and sep:continue
                        if r!=h and (r-speed)%n in cells:continue
                        if protect and r==h and not any((h-d)%n not in cells for d in speeds):continue
                        c=word+(live[r],)
                        yes.add(c)
                        if len(c)<L:
                            for d in speeds if r==h else [speed]:
                                if protect and r==h and (h-d)%n in cells:continue
                                generate(c,live[d:]+live[:d],d,r==h)
                for d in speeds:generate((),deck,d,False)
    return yes


def checks(exe):
    rng=random.Random(741)
    sm=[]
    for n,L in [(3,6),(5,7),(7,4)]:
        deck=list(range(n));rng.shuffle(deck)
        yes=tiny_land(deck,L,exe=="protected")
        both=accepted(deck,L) if exe=="landing" else tiny_land(deck,L,True,True)
        assert not both-yes
        ms=list(product(range(n),repeat=L))
        trials,t=run(exe,[line(deck,ms)])
        for p,row in zip(ms,trials[0]):
            assert row==expected(p,yes),(deck,p,row,expected(p,yes))
        fails=sum(p not in yes for p in ms)
        sm.append([n,L,len(ms),fails,len(yes-both),t])
    assert sum(x[3] for x in sm)>0 and sum(x[4] for x in sm)>0
    plants1=[]
    for alpha,book in zip(ALPH,texts()):
        for deck,f in product(DECKS.values(),(1,3)):
            packet,_,_=plant(book,alpha,deck,f,len(alpha),rng)
            plants1.append(line(deck,packet))
    res,t=run(exe,plants1)
    assert all(len(s)==1 and s[0]<0 for item in res for s in item[:-1])
    return dict(tiny=sm,plants=len(plants1),maxnodes=[max(item[-1][i] for item in res) for i in range(4)],times=t)


def go(exe):
    checks1=checks(exe)
    print(checks1,flush=True)
    data=eyes()
    tags=[];lines=[]
    for (name,B),f in product(DECKS.items(),(1,3)):
        tags.append([name,f])
        lines.append(line(B,[p[f:] for p in data]))
    rows,t=run(exe,lines)
    print(rows,t)
    (OUT/(exe+'.json')).write_text(json.dumps(dict(checks=checks1,tags=tags,rows=rows,times=t))+'\n')


if __name__=='__main__':go(sys.argv[1])
