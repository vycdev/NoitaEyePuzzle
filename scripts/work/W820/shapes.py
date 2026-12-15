"""Preserve only W709's multiplicities; allow independent previous-card orders."""
from decision import *
from collections import Counter


def shape(lang,chart):
    return tuple(sorted(map(len,table(lang,chart,''))))


def eligible(ev,mode,L):
    # Every rank is eligible until repeated visits forbid a particular size.
    ok=[set(range(L+1)) for y in range(N)]
    prior={}
    for y,x,s in ev:
        seen=prior.setdefault((y,x),set())
        for z in seen:
            if z==s:continue
            for m in tuple(ok[y]):
                if m<2:continue
                if c.ordinal(z,m,mode)!=c.ordinal(s,m,mode):
                    ok[y].remove(m)
        seen.add(s)
    return ok


def shortage(domains,sizes):
    need=Counter(sizes)
    # A deficient set of positions can be extended to include all positions
    # of each represented size without adding a single new neighbor.
    for count in range(1,len(need)+1):
        for take in it.combinations(sorted(need),count):
            if 1 in take:continue
            use=set(take)
            supply=sum(bool(use&row) for row in domains)
            demand=sum(m*need[m] for m in take)
            if supply<demand:return [list(take),supply,demand]
    return None


def decide(ev,mode,shapes):
    L=max(max(row) for row in shapes)
    local,graph=graphs([(N,P,mode,83,L,ev)])[0]
    domains=eligible(ev,mode,L)
    for m in range(2,L+1):
        assert local[m]==sum(1<<r for r,z in enumerate(domains) if m in z)
    peeled=[{1}|{m for m in graph if r in graph[m]} for r in range(N)]
    results=[]
    for sizes in shapes:
        count=sizes.count(1)
        singles=sum(not (set(sizes)-{1})&d for d in domains)
        stage='open'
        evidence=None
        for num,d in enumerate((domains,peeled)):
            proof=shortage(d,sizes)
            slots=[{r for r,row in enumerate(d) if m in row} for m in sizes for _ in range(m)]
            assert len(slots)==N and bool(proof)!=c.matching(slots)
            if proof:
                stage='single' if singles>count else ('matching' if not num else 'peel')
                evidence=proof
                break
        assert stage!='open' or singles<=count
        results.append([singles,stage,evidence])
    return results


def check():
    start=cpu()
    g=rng('shapes')
    d=decks()
    stats=Counter()
    for lang,(alpha,text) in enumerate(old.books()):
        for i,rule,mode in MENU:
            base,stop=PAIRS[i]
            chart=g.choice(b.CHARTS)
            sizes=shape(lang,chart)
            deck=g.sample(range(N),N)
            group=[[deck.pop() for _ in range(m)] for m in sizes]
            orders=[[g.sample(row,len(row)) for row in group] for _ in range(83)]
            B,st=d[base],w.start_of(*rule)
            msgs=[]
            for j,L in enumerate(c.LENS):
                off=g.randrange(len(text)-L-1)
                letters=[alpha.index(x) for x in text[off:off+L+1-st]]
                msgs.append(emit(B,rule,mode,stop,[B[74+j],66,5][:st],letters,orders)[0])
            ev=events(trace(B,rule,msgs),stop)
            assert decide(ev,mode,[sizes])[0][1]=='open'
            stats[b.LANGS[lang]+'/'+chart]+=1
    stats['cpu']=cpu()-start
    return stats


def run():
    control=check()
    print(control)
    labels={b.LANGS[lang]+'/'+chart:shape(lang,chart) for lang in (0,1) for chart in b.CHARTS}
    shapes=list(dict.fromkeys(labels.values()))
    out={}
    for pid,d,msgs in packets():
        start=cpu()
        results={}
        for setting in MENU:
            i,rule,mode=setting
            base,stop=PAIRS[i]
            tr=trace(d[base],rule,msgs)
            if tr is None:continue
            results[label(setting)]=decide(events(tr,stop),mode,shapes)
        out[pid]=dict(cpu=cpu()-start,results=results)
        print(pid,out[pid]['cpu'],Counter(z[1] for v in results.values() for z in v),flush=True)
    save('shapes',dict(controls=control,names=labels,shapes=shapes,packets=out))


if __name__=='__main__':run()
