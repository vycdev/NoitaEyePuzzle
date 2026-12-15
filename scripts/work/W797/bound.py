"""Independent lower bound: any cheaper solution must pay only one
original edge for every touched equality component."""
from core_size import make_trials,edges,SEQ,read,closure,it,time,dump,Counter

def graph(es):
    adj={}
    for u,v in es:
        adj.setdefault(u,set()).add(v)
        adj.setdefault(v,set()).add(u)
    groups={}
    for u in adj:
        active=[u]
        seen={u}
        for v in active:
            for w in adj[v]-seen:
                active.append(w)
                seen.add(w)
        groups[u]=min(seen)
    return groups

def verify(data,trials):
    panels=data['panels']
    allowed=[s for s in SEQ if s[0] in panels and s[2] in panels]
    full=graph(edges(allowed))
    base=graph(edges(SEQ[:3]))
    cap=data['minimum']-1
    # Compare every pair of starts directly, including within a panel.
    runs=[]
    for x,y in it.combinations(sorted(full),2):
        p,a=x
        q,b=y
        if full[x]!=full[y]:continue
        if (p,a-1) in full and full[p,a-1]==full.get((q,b-1)):continue
        k=0
        while (p,a+k) in full and full[p,a+k]==full.get((q,b+k)):k+=1
        runs.append((p,a,q,b,k))
    assert sorted(runs)==sorted(map(tuple,data['runs']))
    choices=[]
    for _,_,traces in trials:
        raw=traces[-1]
        opts=set()
        for p,a,q,b,n in runs:
            xs=raw[160*p+a:160*p+a+n]
            ys=raw[160*q+b:160*q+b+n]
            for i,j in it.combinations(range(n),2):
                if (xs[i]==xs[j])==(ys[i]==ys[j]):continue
                req=frozenset(full[p,a+k] for k in range(i,j+1)
                              if base.get((p,a+k),(p,a+k))!=base.get((q,b+k),(q,b+k)))
                assert req
                if len(req)<=cap:opts.add(req)
        choices.append(opts)
    # Combine sets of active components in fixed order. Here they need
    # only be touched, not necessarily connected in the right way.
    states={frozenset()}
    sizes=[]
    for opts in sorted(choices,key=len):
        states={x|y for x in states for y in opts if len(x|y)<=cap}
        sizes.append(len(states))
    assert all(len(s)==cap for s in states)
    # With no money left, all touched components get exactly one supplied
    # edge. Exhaust choices of that edge in each. Test actual closure of
    # the chosen inputs. Cache equivalent contracted links.
    groups={}
    for u,v in edges(allowed[3:]):
        tag=tuple(sorted((base.get(u,u),base.get(v,v))))
        groups.setdefault(full[u],{})[tag]=(u,v)
    forced=edges(SEQ[:3])
    examined=0
    for blocks in sorted(map(sorted,states)):
        for chosen in it.product(*(groups[v].values() for v in blocks)):
            examined+=1
            g=graph(forced+list(chosen))
            for key,phase,values in trials:
                raw=values[-1]
                for p,a,q,b,n in runs:
                    left={}
                    right={}
                    conflict=False
                    for i in range(n):
                        if (p,a+i) not in g or g[p,a+i]!=g.get((q,b+i)):
                            left.clear()
                            right.clear()
                            continue
                        x=raw[160*p+a+i]
                        y=raw[160*q+b+i]
                        if left.setdefault(x,y)!=y or right.setdefault(y,x)!=x:
                            conflict=True
                            break
                    if conflict:break
                else:break
            else:
                raise AssertionError('shorter certificate found')
    return dict(panels=panels,cap=cap,counts=sizes,checked=examined)

if __name__=='__main__':
    tic=time.monotonic()
    t=make_trials()
    results=[verify(r,t) for r in read('core_size')['results']]
    print(results,flush=True)
    dump('bound',dict(results=results,seconds=time.monotonic()-tic))
