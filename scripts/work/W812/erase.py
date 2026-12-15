"""Follow-up 5. Erasure-only relaxation, no assignment at missing clocks."""
from collections import Counter
import ctypes as ct
import json
from itertools import permutations, product
from common import GEN, OUT, W, S, rng, source, save
from solve import Budget
from practice import tiny, plants
from joint import test

residual=ct.CDLL(str(GEN/'joint.so')).remaining
residual.restype=ct.c_int
residual.argtypes=[ct.c_int,ct.c_int,ct.c_char_p,ct.c_char_p,ct.c_uint32]


def differences(n,events):
    edges={}
    for t,a,b,left,right in events:
        if t==0 or a==b:
            if not (left & right):
                return False
            continue
        if b<a:
            a,b,left,right=b,a,right,left
        ds=0
        for r in W.bits(left):
            ds|=W.rotate(right,-r,n)
        edges[a,b]=edges.get((a,b),(1<<n)-2)&ds
        if not edges[a,b]:
            return False
    return W.graph(n,edges) is not None


def explicit(n,events,budget):
    # At equal previous letters the digit can choose any common row.
    work=[]
    for t,a,b,left,right in events:
        ways=[(r,s)for r,s in product(W.bits(left),W.bits(right))
              if (r==s)==(not t or a==b)]
        if not ways:
            return False
        if t and a!=b:
            work.append((a,b,ways))
    images={}
    def bind(todo):
        if not todo:
            return True
        budget.check()
        z=min(range(len(todo)),key=lambda i:((todo[i][0] not in images)+(todo[i][1] not in images),
                                             len(todo[i][2])))
        a,b,ways=todo[z]
        tail=todo[:z]+todo[z+1:]
        for r,s in ways:
            if a in images:
                digits=[(r-images[a])%n]
            elif b in images:
                digits=[(s-images[b])%n]
            else:
                digits=range(n) if images else [0]
            for k in digits:
                u,v=(r-k)%n,(s-k)%n
                if (images[a]!=u if a in images else u in images.values()):
                    continue
                if (images[b]!=v if b in images else v in images.values()):
                    continue
                new=[j for j in (a,b) if j not in images]
                images[a]=u
                images[b]=v
                if bind(tail):
                    return True
                for j in new:
                    del images[j]
        return False
    return bind(work)


def check(c,xs,ys,ceiling,budget,stats):
    n=c.A
    assert len(set(map(len,(*xs,*ys))))==1
    length=len(xs[0])
    rows=[[[sum(1<<r for r in range(n+int(t==0)) if c.D[r][v]==j)
            for j in range(n)] for t,v in enumerate(y)] for y in ys]
    costs=[0]*(n*n)
    freq=Counter()
    for h,x in enumerate(xs):
        for t,a in enumerate(x):
            freq[a]+=1
            for j in range(n):
                z=sum(1<<r for r,q in enumerate(c.Q) if (r<n or not t) and q[c.C[j]]==ys[h][t])
                assert z==rows[h][t][j]
                costs[n*a+j]+=int(not z)
    costs=bytes(costs)
    names=bytes(sorted(freq,key=lambda a:-freq[a]))
    lower=residual(n,len(names),costs,names,0)
    if lower>ceiling:
        return False
    assert ceiling-lower in (0,1)
    sig={}

    def viable(extra,terminal):
        # A forced erasure at either panel's t removes precisely the
        # paired requirements at t and t+1. Unbound visits are ignored.
        good={}
        for t in range(length):
            if all(x[t] in sig for x in xs):
                a,b=(rows[h][t][sig[x[t]]] for h,x in enumerate(xs))
                if a and b:
                    good[t]=a,b
        ev=[(t,xs[0][t-1] if t else 0,xs[1][t-1] if t else 0,a,b)
            for t,(a,b) in good.items() if not t or t-1 in good]
        drops=[-2]
        if extra:
            drops+=sorted({d for t,*_ in ev for d in (t,t-1) if d>=0})
        for d in drops:
            active=[e for e in ev if not d<=e[0]<=d+1]
            stats['tests']+=1
            ok=differences(n,active)
            if not ok or terminal:
                # A failed core remains impossible inside a larger set.
                # Remove superfluous events before explicit enumeration.
                core=active
                if not ok and len(active)>4:
                    for e in reversed(active):
                        trial=[u for u in core if u!=e]
                        if not differences(n,trial):
                            core=trial
                assert explicit(n,core,budget)==ok
                stats['cores' if not ok else 'witnesses']+=1
            if ok:
                return True
        return False

    def search(unbound,used,spent):
        budget.check()
        stats['branches']+=1
        if not unbound:
            return viable(ceiling-spent,True)
        choice=None
        for a in unbound:
            rest=bytes(v for v in unbound if v!=a)
            options=[]
            for j in range(n):
                if used>>j&1:
                    continue
                val=spent+costs[n*a+j]
                if val>ceiling:
                    continue
                price=val+residual(n,len(rest),costs,rest,used|(1<<j))
                if price<=ceiling:
                    options.append((j,val,ceiling-price))
                    if choice and len(options)>=len(choice[1]):
                        break
            if not options:
                return False
            if choice is None or len(options)<len(choice[1]):
                choice=a,options,rest
            if len(choice[1])==1:
                break
        a,options,rest=choice
        for j,val,extra in options:
            sig[a]=j
            if (not rest or viable(extra,False)) and search(rest,used|(1<<j),val):
                return True
            del sig[a]
        return False
    return search(names,0,0)


def truth(c,xs,ys):
    n=c.A
    for sig in permutations(range(n)):
        for p in permutations(range(n)):
            for skip in [None]+[(h,t) for h in range(2) for t in range(len(xs[0]))]:
                for t in range(len(xs[0])):
                    if skip and skip[1]<=t<=skip[1]+1:
                        continue
                    if not any(all(c.Q[(p[x[t-1]]+k)%n if t else k][c.C[sig[x[t]]]]==y[t]
                                   for x,y in zip(xs,ys))for k in range(n+int(not t))):
                        break
                else:
                    # Even at an erased paired clock, all positions still
                    # supplied must individually have a producing row.
                    if all((h,t)==skip or any(q[c.C[sig[a]]]==ys[h][t]for q in c.Q[:n+int(not t)])
                           for h,x in enumerate(xs) for t,a in enumerate(x)):
                        return True
    return False


def controls(text,starts):
    g=rng('erase')
    counts=Counter()
    b=Budget(150)
    for n in (2,3,4):
        for i in range(30):
            c=tiny(g,n)
            xs=[g.choices(range(n),k=7) for _ in range(2)]
            sig,p=g.sample(range(n),n),g.sample(range(n),n)
            k=[g.randrange(n+1)]+g.choices(range(n),k=6)
            ys=[[c.Q[(p[x[t-1]]+k[t])%n if t else k[t]][c.C[sig[j]]]for t,j in enumerate(x)]for x in xs]
            for _ in range(i%4):
                ys[g.randrange(2)][g.randrange(7)]=g.randrange(n+2)
            result=check(c,xs,ys,1,b,Counter())
            assert result==truth(c,xs,ys)
            counts['pass' if result else 'fail']+=1
    for c,rep,_,xs,ys,_,_ in plants(text,starts,1,'erasures'):
        assert check(c,xs,ys,0,b,Counter())
        xs=list(map(bytearray,xs))
        t=g.randrange(64)
        xs[0][t]=(xs[0][t]+1)%30
        assert check(c,xs,ys,1,b,Counter())
        counts['plants']+=1
    return dict(counts=counts,cpu=b.elapsed())


if __name__=='__main__':
    text,starts=source()
    proof=controls(text,starts)
    print(proof,flush=True)
    tag,w,decks=list(S.packets())[-1]
    budget=Budget(300)
    out=[]
    for ref in json.loads((OUT/'joint.json').read_text())['rows']:
        cid=ref['cid']
        if ref['assignment']>24:
            continue
        c=S.cell(cid,decks)
        ys,_=S.traces(c,w)
        obs=[ys[i][:64]for i in (0,6)]
        near=[]
        info=test(c,text,starts,obs,budget,24,near)
        assert all(ref[j]==v for j,v in info.items()if j!='cpu')
        stats=Counter()
        hits=0
        for pair in near:
            budget.check(True)
            hits+=check(c,[text[j:j+64]for j in pair],obs,24,budget,stats)
        out.append(dict(cid=cid,checked=len(near),hits=hits,stats=stats))
        print(out[-1],budget.elapsed(),flush=True)
    save('erasures',dict(rows=out,controls=proof,cpu=budget.elapsed()))
