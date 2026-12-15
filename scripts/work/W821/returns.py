"""Necessary edits when identical card histories cannot explain another split."""
from time import process_time
from core import L, RULES, old, base, encode, keyed, prepare, rng, clock, save
from run import packets


def minimum(pairs,lo,hi):
    # All intervals ending at i require either the current edit or the preceding one.
    dp = [0,10**6]
    for i in range(lo,hi+1):
        dp = [min((v+x for p,v in enumerate(dp)
                   if all(x or (a<i and p) for a,b in pairs if b==i)),default=10**6)
              for x in (0,1)]
    # Earliest-right-end hitting greedily also gives a disjoint packing of this size.
    hits = []
    for a,b in sorted(pairs,key=lambda p:p[1]):
        if not hits or a>hits[-1]:
            hits.append(b)
    assert min(dp)==len(hits)
    return len(hits)


def inspect(a,b,f,lo,hi,last):
    assert a[f:lo]==b[f:lo] and a[lo]!=b[lo] and lo>f
    pairs = [(lo,lo)]
    events = []
    for i in range(lo+1,hi+1):
        if a[i]==b[i] or a[i-1]!=b[i-1]:
            continue
        g = a[i-1]
        h,k = [[j for j in range(f,i-1) if z[j]==g] for z in (a,b)]
        same = (h[-1:]==k[-1:]) if last else (h==k)
        if same:
            pairs.append((i-1,i))
        events.append([i,g,h,k,same])
    # Independent forward check. Assign a unique bit to every visit clock.
    u,v = [0]*83,[0]*83
    found = [(lo,lo)]
    for j in range(f,hi):
        x,y = a[j],b[j]
        if j>=lo and x==y and a[j+1]!=b[j+1] and u[x]==v[y]:
            found.append((j,j+1))
        u[x] = 1<<j if last else u[x] | (1<<j)
        v[y] = 1<<j if last else v[y] | (1<<j)
    assert pairs==found
    return dict(pairs=pairs,events=events,bound=minimum(pairs,lo,hi))


def practice():
    book = base.book('FI30')
    out = {}
    for cid in (6,7):
        c = old.cell(cid)
        for rule in RULES:
            r = rng('rejoin',cid,rule)
            pi = keyed(c,L.KEYS[0])
            head = [base.C0[0],66,5][:c.frame]
            for i in range(100):
                start = r.randrange(len(book)-64+1)
                js = L.text_letters(c,book[start:start+64])
                other = js.copy()
                other[20] = (other[20]+r.randint(1,29))%30
                a,b = [encode(c,head,c.A,pi,rule,x) for x in (js,other)]
                lo = c.frame+20
                res = inspect(a,b,c.frame,lo,len(a)-1,rule[0]=='O')
                assert res['bound']==1 and res['pairs']==[(lo,lo)]
                z = next((t for t in range(lo+5,len(a)) if
                          a[t-4:t]==b[t-4:t] and a[t]!=b[t]),None)
                if z is not None:
                    # No edit at either adjacent position. A memory difference is required.
                    assert any(t==z and not same for t,g,h,k,same in res['events'])
                    out[str(cid)+rule] = dict(trial=i,split=z)
                    break
            else:
                raise RuntimeError(rule)
    return out


def evaluate(w):
    out = {}
    for s,t,lo,hi in [(0,1,25,55),(6,8,21,42)]:
        for f in (1,3):
            assert all(w[s][i]!=w[t][i] for i in range(lo,lo+4))
            assert w[s][lo+4]==w[t][lo+4]
            for last in (False,True):
                result = inspect(w[s],w[t],f,lo,hi,last)
                result['first_only_possible'] = not any(a>lo+3 for a,b in result['pairs'])
                label = f'{base.PANELS[s]}_{base.PANELS[t]}_{f}_'+('last' if last else 'all')
                out[label] = result
    return out


if __name__=='__main__':
    start = clock()
    cpu = process_time()
    prepare()
    out = dict(practice=practice())
    prepare(True)
    control = None
    for name,w,_ in packets('null'):
        current = evaluate(w)
        shape = {k:(v['pairs'],v['bound']) for k,v in current.items()}
        if control is None:
            control = shape
        assert shape==control
    out['comparisons'] = process_time()-cpu
    cpu = process_time()
    _,w,_ = next(packets('eyes'))
    out['eyes'] = evaluate(w)
    assert control=={k:(v['pairs'],v['bound']) for k,v in out['eyes'].items()}
    out.update(eye_cpu=process_time()-cpu,start=start,end=clock())
    assert max(out['eye_cpu'],out['comparisons'])<5
    save('returns',out)
    print(control)
