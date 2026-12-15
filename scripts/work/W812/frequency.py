"""Follow-up 6. Practice only. What do the supplied letters determine?"""
from itertools import product, permutations
from collections import Counter, defaultdict
from common import S, W, STAGES, source, save, rng
from practice import tiny, plants
from pairindex import Fast
from solve import Budget, Test, singles, match_or_prove
from run import counters


def images(T,xs,ys,wires=None):
    data=Test(T.c,T.budget)
    dom=data.prepare(xs,ys)
    assert {j:set(W.bits(m))for j,m in dom.items()}==data.forward_domains(xs,ys)
    for a,d in dom.items():
        raw=set(W.bits(d))
        accepted=set()
        matched=set()
        for v in raw:
            trial=dom.copy()
            trial[a]=1<<v
            hit,hall=match_or_prove(trial)
            if hit is None:
                assert len(set.union(*(set(W.bits(trial[j])) for j in hall)))<len(hall)
                continue
            assert hit[a]==v
            matched.add(v)
            if T.decide(xs,ys,wires,required=a,value=v)=='ok':
                accepted.add(v)
        yield a,raw,matched,accepted


def tiny_queries(budget):
    g=rng('force')
    counts=Counter()
    for n in (2,3,4):
        for i in range(24):
            c=tiny(g,n)
            T=Fast(c,budget)
            xs=[bytes(g.choices(range(n),k=k)) for k in (4,3)]
            p,s=g.sample(range(n),n),g.sample(range(n),n)
            k=[g.randrange(n+1)]+g.choices(range(n),k=3)
            ys=[[c.Q[(p[x[t-1]]+k[t])%n if t else k[t]][c.C[s[j]]] for t,j in enumerate(x)] for x in xs]
            if i%2:
                ys[1][-1]=g.randrange(n+2)
            legal=[]
            for sig in permutations(range(n)):
                if any(all(any(all(c.Q[(pi[x[t-1]]+d)%n if t else d][c.C[sig[x[t]]]]==y[t]
                                   for x,y in zip(xs,ys) if t<len(x))
                               for d in range(n+(not t))) for t in range(4))
                       for pi in permutations(range(n))):
                    legal.append(sig)
            for a,raw,matched,accepted in images(T,xs,ys):
                assert accepted=={sig[a]for sig in legal}
                counts['queries']+=n
                counts['ok']+=len(accepted)
    return counts


def pattern(pair):
    seen={}
    return bytes(seen.setdefault(j,len(seen)) for x in pair for j in x)


def book_search(T,text,starts,xs,ys,wires,chosen):
    panels=[singles(T.c,text,starts,y,first)[1] for y,first in zip(ys,(24,20))]
    outcome=[]
    for level,n in [(1,40),(2,64)]:
        view=[counters(text,s[level],n) for s in panels]
        assert all(chosen[i] in panels[i][level]for i in range(2))
        ref=tuple(x[:n]for x in xs)
        obs=[y[:n]for y in ys]
        winners=set()
        for a,b in product(*view):
            if T.decide([a,b],obs,wires)=='ok':
                winners.add((a,b))
        assert ref in winners
        outcome.append(dict(n=n,pairs=len(view[0])*len(view[1]),strings=len(winners),
                            locations=sum(view[0][a]*view[1][b] for a,b in winners),
                            shapes=len({pattern(pair)for pair in winners})))
    return outcome


if __name__=='__main__':
    text,starts=source()
    budget=Budget(600)
    small=tiny_queries(budget)
    print(small,budget.elapsed(),flush=True)
    records=[]
    hist=defaultdict(Counter)
    for c,rep,chosen,xs,ys,wires,key in plants(text,starts,8,'frequency'):
        T=Fast(c,budget)
        kind=('identical','common','independent','independent')[rep%4]
        if kind=='common':
            assert xs[0][:3]==xs[1][:3] and xs[0]!=xs[1]
        assert chosen[0]!=chosen[1] and (xs[0]==xs[1])==(kind=='identical')
        row=dict(cid=c.cid,rep=rep,kind=kind)
        for lengths in STAGES:
            u=[x[:n]for x,n in zip(xs,lengths)]
            v=[y[:n]for y,n in zip(ys,lengths)]
            counts=Counter(u[0]+u[1])
            for a,raw,matching,accepted in images(T,u,v,wires):
                assert key[2][a] in accepted
                group=min(4,counts[a])
                if group==3: group=2
                for title,domain in zip(('raw','matching','clock'),(raw,matching,accepted)):
                    hist[kind,lengths[0],group,title][len(domain)]+=1
        row.update(book=book_search(T,text,starts,xs,ys,wires,chosen),stats=T.stats)
        records.append(row)
        if rep==7:
            print(c.cid,budget.elapsed(),budget.joins,flush=True)
    save('frequency',dict(tiny=small,rows=records,hist=[[*k,v]for k,v in sorted(hist.items())],
                          cpu=budget.elapsed(),calls=budget.joins))
