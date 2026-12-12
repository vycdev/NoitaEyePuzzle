"""Full decision calibration and exact T support."""
import math,json,time
from collections import Counter
from itertools import permutations,product
import screen,replay

def plants(mode,s,case):
    r=screen.rng('P',case)
    b={}
    k=screen.LABELS[case%9]
    t=screen.tokens(mode)
    loc=list(range(1,9))+list(range(s,s+20))
    ranks=r.sample(range(83),83)
    while ranks[0]==66:
        ranks=r.sample(range(83),83)
    code=dict(zip(dict.fromkeys(t),ranks))
    fixed=dict(zip(loc,[code[c] for c in t]))
    for key,n in zip(screen.LABELS,[98,102,117,101,136,123,118,119,113]):
        row=[66]
        f=fixed if key==k else {}
        for j in range(1,n):
            x=f.get(j)
            while x is None or x==row[-1] or x==f.get(j+1):
                assert j not in f
                x=r.randrange(83)
            row.append(x)
        assert screen.clean(row)
        b[key]=row
    bad={key:v[:] for key,v in b.items()}
    new=next(v for v in ranks if v not in fixed.values() and v!=b[k][s+20])
    bad[k][s+19]=new
    assert screen.clean(bad[k])
    return b,bad

def tails(b,s,case):
    score=screen.search(b,s)
    if score==(0,0):
        return [0,0,1000,1000,False]
    exceed=[1,1]
    # The seven aligned positions must all agree in any exact trial,
    # for either mode and any draw of the middle letters.
    for i in range(999):
        r=screen.rng('PN'+str(case),i)
        x={}
        for k,row in b.items():
            while True:
                a=row[1:]
                r.shuffle(a)
                z=[row[0]]+a
                if screen.clean(z):
                    x[k]=z
                    break
        if any(z[1:8]==z[p+13:p+20] for z in x.values() for p in (9,25)):
            exceed[0]+=screen.search(x,s)>=score
        r=screen.rng('PT'+str(case),i)
        y=list(screen.MID)
        r.shuffle(y)
        exceed[1]+=screen.search(b,s,''.join(y))>=score
    return [*score,*exceed,min(exceed)<=25 and max(exceed)<=50]

def analytical():
    # Prefix signature pruning of all distinct letter orderings.
    targets=[replay.sig(t) for t in replay.phrases(screen.MID)]
    out={}
    for mode in screen.MODES:
        t=screen.tokens(mode)
        possible=set()
        def visit(prefix,counts):
            mid=prefix+'?'*(13-len(prefix))
            pat=replay.sig(screen.tokens(mode,mid)[:8+len(prefix)])
            if not any(z[:len(pat)]==pat for z in targets):
                return
            if len(prefix)==13:
                a=replay.sig(screen.tokens(mode,prefix))
                for i,z in enumerate(targets):
                    if z==a:
                        possible.add((i,prefix))
                return
            for c,n in counts.items():
                if n:
                    counts[c]-=1
                    visit(prefix+c,counts)
                    counts[c]+=1
        visit('',Counter(screen.MID))
        out[mode]=sorted(possible)
    allpairs={(i,m,mid) for m,v in out.items() for i,mid in v}
    within={(i,m,mid) for i,m,mid in allpairs if all(Counter(mid[a:b])==Counter(screen.MID[a:b])
                                                     for a,b in [(0,5),(5,11),(11,13)])}
    direct=set()
    n=0
    for blocks in product(*(sorted(set(permutations(word))) for word in ('SAUNA','SYSTEM','ON'))):
        n+=1
        mid=''.join(''.join(v) for v in blocks)
        for i,z in enumerate(targets):
            for m in screen.MODES:
                if screen.trial(screen.tokens(m,mid),z)[0]:
                    direct.add((i,m,mid))
    assert direct==within
    denom=math.factorial(13)//math.prod(math.factorial(v) for v in Counter(screen.MID).values())
    return dict(T=out,I=sorted(within),total_T=denom,total_I=n)

def main():
    start=time.monotonic()
    out={'exact':analytical()}
    print(out,flush=True)
    s=dict.fromkeys(screen.LABELS,25)
    for z,(mode,u) in enumerate(product(screen.MODES,(9,25))):
        trials=[]
        for i in range(24):
            case=24*z+i
            trials.append([tails(x,s,case) for x in plants(mode,u,case)])
        out[mode+str(u)]=trials
        print(mode,u,[sum(t[k][-1] for t in trials) for k in range(2)],time.monotonic()-start,flush=True)
    out['seconds']=time.monotonic()-start
    (screen.OUT/'power.json').write_text(json.dumps(out,indent=2)+'\n')

if __name__=='__main__':
    main()
