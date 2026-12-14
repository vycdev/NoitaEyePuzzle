"""Follow-up 1. Free mixture at each successive row. The terminal must be new."""
from itertools import product
from model import P, M, S, Budget, held_direct, held_explicit, save, base, LIMIT, shuffle, MENU


def local(x,n,r):
    # W681 permits no hold for n=83 too. Such lengths require either 83
    # or 82 raw labels, so skipping a seen nonterminal still works.
    reference = held_explicit(x,n,r)
    assert reference.keys()==held_direct(x,n,r)
    header = ((n-r)*x+r*(P//2))//P
    used = set()
    rows = {}
    for d in range(1,LIMIT+1):
        prev = x*pow(M,-d,P)%P
        if len(used)>=80:
            h = None if n==82 else min(used) if len(used)>=81 else min(set(range(n))-used-{header})
            f = 81-len(used)+(h in used)
            assert f in (0,1)
            rows[prev] = (d,n,r,f,h)
        b = ((n-r)*prev+r*(P//2))//P
        if b==header:
            break
        used.add(b)
    else:
        raise TimeoutError('no repeat')
    assert {v:w[0] for v,w in rows.items()}==reference
    return rows


def independent(x,n,r):
    # Scan up to a complete block strictly before the terminal draw.
    # This proves that no start any earlier can first complete here.
    draws = []
    bins = set()
    v = x
    for idx in range(LIMIT+1):
        q,mod = divmod((n-r)*v,P)
        j = q+int(r and 2*mod>P)
        draws.append(j)
        if idx:
            bins.add(j)
        if len(bins)==n:
            break
        v = (v+((v*pow(-P,-1,M))%M)*P)//M
    else:
        raise TimeoutError('no complete block')
    found = set()
    for d in range(81,len(draws)):
        # Build masks for the first d-1 draws and for all d in forward order.
        mask = 0
        for b in reversed(draws[1:d]):
            mask |= 1<<b
        last = mask | 1<<draws[0]
        if mask==last:
            continue
        for h in ([None] if n==82 else range(n)):
            allow = -1 if h is None else ~(1<<h)
            before,after = (a & allow for a in (mask,last))
            if after.bit_count() in (81,82) and before!=after:
                found.add(x*pow(M,-d,P)%P)
                break
    return found,len(draws)-1


def run():
    b=Budget()
    gaps = {m-1+s:(m,s) for *_,m,s in MENU}
    result = {}
    count = high = 0
    for gap,(m,s) in sorted(gaps.items()):
        x = S*pow(M,-gap,P)%P
        frontier = {x:[]}
        stats = []
        for depth in range(1,39):
            nxt = {}
            rows = []
            for cur,hist in sorted(frontier.items()):
                for n,r in product((82,83),(1,0)):
                    choices = local(cur,n,r)
                    direct,limit = independent(cur,n,r)
                    assert direct==set(choices)
                    count += 1
                    high = max(high,limit)
                    rows.append([cur,n,r,len(choices),sorted(v[0] for v in choices.values())])
                    for prev,v in choices.items():
                        d,_,_,f,h = v
                        pt = ('0','1/2') if r else (1,0)
                        assert base.forward(prev,n,pt,f,h)[:2]==(cur,d)
                        nxt[prev] = hist+[(d,n,pt,f,h)]
                if len(nxt)>100000:
                    raise TimeoutError('layer')
            b.report()
            stats.append(dict(depth=depth,starts=len(nxt),rows=rows))
            if not nxt:
                break
            seed,hist = next(iter(nxt.items()))
            assert base.replay(x,hist)==seed
            assert shuffle(x,m,s)[0]==S and base.deal(S)[2][74:]==base.check_deal()['c0']
            frontier=nxt
        result[gap]=stats
        print(gap,[v['starts'] for v in stats],flush=True)
    save('free',dict(gaps=result,checks=count,max_window=high,time=b.report()))
    print(count,high,b.report())


if __name__=='__main__':
    run()
