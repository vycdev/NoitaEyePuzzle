"""Positive, negative and exhaustive controls. No target trials here."""
from collections import Counter, defaultdict
from itertools import product, permutations
from types import SimpleNamespace
import time
from common import S, L, IDS, STAGES, source, perm, rng, save, wire, W
from pairindex import Fast, joined
from solve import Budget, Test, singles


def tiny(g, n):
    q = [perm(g,n+2) for _ in range(n+1)]
    cols = g.sample(range(n+2),n)
    D = [[cols.index(row.index(y)) if row.index(y) in cols else -1
          for y in range(n+2)] for row in q]
    return SimpleNamespace(A=n, Q=q, C=cols, D=D, tape=[0]*64)


def exhaustive(c,xs):
    # Direct forward enumeration, including every common digit sequence.
    n = c.A
    ans = set()
    for p,s,r,k in product(permutations(range(n)),permutations(range(n)),
                           range(n+1),product(range(n),repeat=max(map(len,xs))-1)):
        ans.add(tuple(tuple(c.Q[r if not t else (p[x[t-1]]+k[t-1])%n][c.C[s[j]]]
                            for t,j in enumerate(x)) for x in xs))
    return ans


def small(budget):
    ans = {}
    for n in (2,3,4):
        g=rng('tiny',n)
        counts=Counter()
        for i in range({2:20,3:24,4:6}[n]):
            c=tiny(g,n)
            T=Test(c,budget)
            fast=Fast(c,budget)
            xs = [tuple(g.choices(range(n),k=m)) for m in ((3,2) if i%2 else (3,3))]
            truth = exhaustive(c,xs)
            # All observation pairs on two letters, then both random and
            # planted observations as the alphabet grows.
            if n==2:
                tests=product(*(product(range(n+2),repeat=len(x)) for x in xs))
            else:
                tests=[tuple(tuple(g.choices(range(n+2),k=len(x))) for x in xs) for _ in range(100)]
                tests.extend(g.sample(sorted(truth),min(100,len(truth))))
            for ys in tests:
                reason=T.decide(xs,ys)
                assert (reason=='ok')==(ys in truth)
                assert (fast.decide(xs,ys)=='ok')==(ys in truth)
                counts[reason]+=1
        ans[n]=counts
    # A packing obstruction and then a legal disconnected translation.
    assert W.graph(4,{(0,1):1<<2,(2,3):1<<1}) is None
    assert W.graph(4,{(0,1):1<<2,(2,3):1<<2}) is not None
    return ans


def plants(text, starts, runs=4, tag='practice'):
    duplicate = defaultdict(list)
    for i in starts:
        duplicate[text[i:i+64]].append(i)
    aliases = [v for v in duplicate.values() if len(v)>1]
    byfirst = defaultdict(list)
    for i in starts:
        byfirst[text[i:i+3]].append(i)
    for cid in IDS:
        c=S.cell(cid)
        for rep in range(runs):
            g=rng(tag,cid,rep)
            a,b=g.sample(starts,2)
            if rep%4==0:
                a,b=g.sample(g.choice(aliases),2)
            elif rep%4==1:
                b=g.choice([j for j in byfirst[text[a:a+3]] if text[j:j+64]!=text[a:a+64]] or [a])
            xs=[text[i:i+64] for i in (a,b)]
            pi,sig=perm(g,30),perm(g,30)
            r=30 if rep%4==0 else g.randrange(31)
            k=g.choices(range(30),k=64)
            heads=[[S.base.C0[i],66,5][:c.frame] for i in (0,6)]
            wires=[wire(c,x,r,pi,sig,k,h) for x,h in zip(xs,heads)]
            ys=[L.trace(c,w) for w in wires]
            yield c, rep, (a,b), xs, ys, wires, (r,pi,sig,k)


def practice(text, starts, budget):
    counts=Counter()
    steps=Counter()
    for c,rep,_,xs,ys,wires,key in plants(text,starts):
        T=Test(c,budget)
        fast=Fast(c,budget)
        for lens in STAGES:
            u=[x[:n] for x,n in zip(xs,lens)]
            v=[y[:n] for y,n in zip(ys,lens)]
            assert T.decide(u,v,wires)=='ok'
            assert fast.decide(u,v,wires)=='ok'
            view=[Counter([x]) for x in u]
            pairs,*_=joined(c,v,view,50)
            assert pairs==[tuple(u)]
            counts['pass_'+str(lens[0])]+=1
        w,reason=W.join(c,T.M,xs,ys,'F')
        counts['ordinary_'+reason]+=1
        assert w is None
        counts['same64']+=int(xs[0]==xs[1])
        counts['same3']+=int(xs[0][:3]==xs[1][:3])
        counts['reset30']+=int(key[0]==30)
        # Exact conflicting joins. A single physical passage twice with
        # independent E4 clock from t=1, or inconsistent initial rows.
        r,p,s,k=key
        ix=rep%2
        k2=k.copy()
        if ix:
            k2[1]=(k[1]+next(j for j in range(1,30)
                              if c.Q[(p[xs[0][0]]+k[1]+j)%30][c.C[s[xs[0][1]]]]!=ys[0][1]))%30
            r2=r
        else:
            r2=next(j for j in range(31) if c.Q[j][c.C[s[xs[0][0]]]]!=ys[0][0])
        b=wire(c,xs[0],r2,p,s,k2,wires[1][:c.frame])
        other=L.trace(c,b)
        assert ys[0][:ix]==other[:ix] and ys[0][ix]!=other[ix]
        assert T.decide([xs[0]]*2,[ys[0],other])!='ok'
        assert fast.decide([xs[0]]*2,[ys[0],other])!='ok'
        counts['conflict_'+str(ix)]+=1
        # Compare compiled matching/coverage against W782.match on the
        # planted strings and a small source pool in every role.
        for h,(n,y) in enumerate(zip((24,20),ys)):
            x=xs[h]
            pack=x+text[:200]
            _,surv=singles(c,pack,list(range(201)),y,n)
            for m,pool in zip((n,40,64),surv):
                assert 0 in pool
                assert pool==[i for i in range(201) if W.match(T.domain(pack[i:i+m],y))]
            counts['scan_offsets']+=201
        # Small pools. Compare every indexed block against simple enumeration,
        # including a direct exhaustive decision on all cross-pairs.
        obs=[y[:n] for y,n in zip(ys,(24,20))]
        view=[]
        for x,y,n in zip(xs,obs,(24,20)):
            group=Counter([x[:n]])
            for start in range(600):
                u=text[start:start+n]
                if W.match(T.domain(u,y)):
                    group[u]+=1
                    if len(group)>=10:
                        break
            view.append(group)
        hits,*_=joined(c,obs,view,200)
        for u,v in product(*view):
            result=fast.decide([u,v],obs)
            assert result!='ok' or (u,v) in hits
            counts['indexed_crosschecks']+=1
        steps.update(T.stats)
    return dict(counts=counts,steps=steps)


def fork():
    out=[]
    for lang in ('FI30','EN27'):
        text=S.book(lang)
        cells=[L.Cell(i if lang=='FI30' else i-4) for i in IDS]
        for k in range(1,5):
            g=rng('X4',lang,k)
            hist=Counter()
            for trial in range(2000):
                c=cells[trial%12]
                n=c.A
                assert c.lang==lang
                a=g.randrange(len(text)-63)
                x=text[a:a+64]
                while True:
                    b=g.randrange(len(text)-k+1)
                    patch=text[b:b+k]
                    if patch[0]!=x[20] and patch[-1]!=x[19+k]:
                        break
                x2=x[:20]+patch+x[20+k:]
                r,p,s,d=g.randrange(n+1),perm(g,n),perm(g,n),g.choices(range(n),k=64)
                hd=[50,66,5][:c.frame]
                pair=[wire(c,u,r,p,s,d,hd) for u in (x,x2)]
                same=[u==v for u,v in zip(*pair)][c.frame:]
                assert all(same[:20]) and not same[20]
                # Independent arithmetic skip of previous glyph.
                for u,w in zip((x,x2),pair):
                    prev=c.B[0] if c.frame==1 else hd[2]
                    for t,j in enumerate(u):
                        z=r if not t else (p[u[t-1]]+d[t])%n
                        y=c.Q[z][c.C[s[j]]]
                        prev=c.B[y+(c.B.index(prev)<=y)]
                        assert prev==w[c.frame+t]
                z=next((i for i in range(1,41) if all(same[20+i:24+i])),41)
                hist[z]+=1
            q=sorted(hist.elements())
            out.append(dict(lang=lang,k=k,hist=hist,median=(q[999]+q[1000])/2,
                            short=sum(v<=4 for v in q),censored=hist[41]))
    return out


if __name__=='__main__':
    budget=Budget(600)
    S.validate_deal()
    text,starts=source()
    a=small(budget)
    print(a,budget.elapsed(),flush=True)
    b=practice(text,starts,budget)
    print(b,budget.elapsed(),flush=True)
    f=fork()
    print(f,budget.elapsed(),flush=True)
    save('controls',dict(tiny=a,Finnish=b,X4=f,cpu=budget.elapsed()))
