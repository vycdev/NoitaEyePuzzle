"""Exact location sweep and separate counts via positional joins."""
from collections import Counter, defaultdict
from itertools import combinations
import json,time
import screen, replay

def windows(b,n):
    return [(k,i,v[i:i+n]) for k,v in b.items() for i in range(1,len(v)-n+1)]

def paircounts(b):
    h=windows(b,8)
    c=windows(b,20)
    ss=windows(b,7)
    ans=defaultdict(Counter)
    for (a,i,x),(d,j,y) in combinations(ss,2):
        if a==d and j<i+7:
            continue
        name='single7' if a==d else 'cross7'
        agree=[u==v for u,v in zip(x,y)]
        ans[name][sum(agree)]+=1
        run=max(map(len,''.join('1' if v else ' ' for v in agree).split()),default=0)
        ans[name+'run'][run]+=1
    for a,i,x in h:
        for d,j,y in c:
            if a==d and j<i+8:
                continue
            name='single' if a==d else 'cross'
            eq=sum(u==v for u,v in zip(x,y[13:]))
            ans[name][eq]+=1
            if eq==7:
                for m in screen.MODES:
                    if screen.trial(screen.tokens(m),x+y)[0]:
                        ans['hits'][name+m]+=1
    for m in screen.MODES:
        t=screen.tokens(m)[8:]
        ans['clause'][m]=sum(screen.conflict(t,y) is None for _,_,y in c)
    return dict(ans)

def join(b):
    # For each matching rank pair, vote for all possible enclosing windows.
    ans=defaultdict(Counter)
    index=defaultdict(list)
    for a,row in b.items():
        for i in range(1,len(row)):
            index[row[i]].append((a,i))
    votes=defaultdict(int)
    for sites in index.values():
        for (a,i),(d,j) in combinations(sites,2):
            if a==d and j-i<7:
                continue
            for z in range(7):
                if 1<=i-z<=len(b[a])-7 and 1<=j-z<=len(b[d])-7:
                    votes[a,i-z,d,j-z]|=1<<z
    lens=[len(v)-1 for v in b.values()]
    for a,n in enumerate(lens):
        ans['single'][0]+=(n-27)*(n-26)//2
        ans['single7'][0]+=(n-13)*(n-12)//2
        for m in lens[a+1:]:
            ans['cross'][0]+=(n-7)*(m-19)+(m-7)*(n-19)
            ans['cross7'][0]+=(n-6)*(m-6)
    for k in ['single7','cross7']:
        ans[k+'run'][0]=ans[k][0]
    pats=[replay.sig(t) for t in replay.phrases(screen.MID)]
    def add(k,v):
        ans[k][0]-=1
        ans[k][v]+=1
    for (a,i,d,j),mask in votes.items():
        name='single' if a==d else 'cross'
        count=bin(mask).count('1')
        add(name+'7',count)
        add(name+'7run',max(map(len,bin(mask)[2:].split('0'))))
        for p,u,q,v in [(a,i,d,j),(d,j,a,i)]:
            if u+8>len(b[p]) or v<14 or (p==q and v<u+21):
                continue
            add(name,count)
            if count==7:
                sig=replay.sig(b[p][u:u+8]+b[q][v-13:v+7])
                for mode,pat in zip(screen.MODES,pats):
                    if sig==pat:
                        ans['hits'][name+mode]+=1
    for mode,t in zip(screen.MODES,replay.phrases(screen.MID)):
        pat=replay.sig(t[8:])
        ans['clause'][mode]=sum(replay.sig(v[i:i+20])==pat for v in b.values() for i in range(1,len(v)-19))
    return dict(ans)

def check(b):
    a=paircounts(b)
    r=join(b)
    assert a==r,(a,r)
    return a

if __name__=='__main__':
    start=time.monotonic()
    for mode,t in zip(screen.MODES,replay.phrases(screen.MID)):
        w=replay.sig(t)
        x={'a':[82]+w[:8]+list(range(30,39))+w[8:],'b':[82]+list(range(30,40))+w[8:]}
        a=check(x)
        assert a['hits']['single'+mode] and a['hits']['cross'+mode]
        for v in x.values():
            v[-1]=79
        assert 'hits' not in check(x)
    b,s=screen.load()
    assert b==replay.read()
    report=check(b)
    report['seconds']=time.monotonic()-start
    print(report)
    (screen.OUT/'locations.json').write_text(json.dumps(report,indent=2)+'\n')
