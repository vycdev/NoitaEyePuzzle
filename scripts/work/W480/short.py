"""Follow-up 1. Windows and lone halves at the attested example's scale."""
from screen import OUT, read, trie, charts, Counter, product, permutations, np, json, perf_counter
from itertools import combinations


def strips(t,nodes):
    for d,g in nodes:
        rep = next(iter(g.values()))[0]
        for k in range(d-7):
            yield f'H{d}.{k}',[t[rep][k:k+8]]
        for k in range(9):
            def part(i,rev):
                return t[i][d+k:d+k+4][::rev]
            for a in g.values():
                yield f'L{d}.{k}.{a[0]}',[part(i,1) for i in a]
            for a,b in permutations(g.values(),2):
                for s,q in product((1,-1),repeat=2):
                    yield f'F{d}.{k}.{a[0]}-{b[0]}.{s}.{q}',[
                        [x for pair in zip(part(i,s),part(j,q)) for x in pair]
                        for i,j in product(a,b)]


def tables():
    words = np.array([list(map(int,np.base_repr(i,5).zfill(3))) for i in range(83)])
    raw = np.array([words[:,order]@[25,5,1] for order in [(0,2,1),(1,2,0)]])
    return np.concatenate([charts(),raw[None,:,:]])


def flags(z,check):
    # draw x sibling x chart x cell. Axis -1 in output is rule.
    n = z.shape[-1]
    if check:
        i,j = np.triu_indices(n,1)
        # Exact steps from the endpoints and zero inversions for unit,
        # endpoint plus constant parity and zero inversions for double.
        before,after = z[...,i],z[...,j]
        inc = np.all(before<after,-1)
        dec = np.all(before>after,-1)
        span = z[...,-1]-z[...,0]
        even = ((z%2)==(z[...,:1]%2)).all(-1)
        modes = [inc,inc&(span==n-1),inc&even&(span==2*n-2),
                 dec,dec&(span==1-n),dec&even&(span==2-2*n)]
    else:
        d = np.diff(z,axis=-1)
        modes = [np.all(x,axis=-1) for x in (d>0,d==1,d==2,d<0,d==-1,d==-2)]
    return np.stack(modes,-1).all(axis=1)


def plants():
    for s,q,sign in product((1,-1),repeat=3):
        for step in (1,2):
            seq = list(range(5,5+8*step,step))[::sign]
            a,b = seq[::2][::s],seq[1::2][::q]
            t = {name:[(v,0) for v in x+[50]*8] for name,x in zip('abc',[a,a,b])}
            node = [(0,{a[0]:['a','b'],b[0]:['c']})]
            def run():
                w = dict(strips(t,node))
                for key in [f'F0.0.a-c.{s}.{q}','L0.0.a']:
                    z = np.array(w[key])[None,:,None,:,0]
                    f = flags(z,False)
                    assert np.array_equal(f,flags(z,True))
                    if key[0]=='L':
                        assert f[...,2::3].any()==(step==1 and t['a']==t['b'])
                    else:
                        assert f[0,0,(0 if sign==1 else 3)+step]==(t['a']==t['b'])
            run()
            t['b'][1],t['b'][2] = t['b'][2],t['b'][1]
            run()


def draws(t):
    rng = np.random.default_rng(20261203481)
    out = [np.arange(83)]+[rng.permutation(83) for _ in range(1999)]
    count = Counter(x for w in t.values() for x,o in w)
    blocks = [[x for x in range(83) if x not in (5,66) and low<=count[x]<high]
              for low,high in [(1,10),(10,15),(15,1028)]]
    print('block sizes',list(map(len,blocks)))
    for _ in range(1999):
        p = np.arange(83)
        for block in blocks:
            p[block] = rng.permutation(block)
        out.append(p)
    return np.array(out,dtype=np.int16)


def main():
    start = perf_counter()
    plants()
    t = read()
    p = draws(t)
    h = tables().astype(np.int16)
    counts = Counter()
    wins = []
    calls = np.zeros((len(p),3),bool)
    bytype = np.zeros((len(p),3),bool)
    checked = 0
    for name,w in strips(t,trie(t)):
        kind = name[0]
        counts[kind]+=1
        v,o = np.array(w).transpose(2,0,1)
        z = h[:,o,p[:,v]].transpose(1,2,0,3)
        f = flags(z,False)
        # Independent all-pairs replay on every draw.
        sample = slice(None)
        assert np.array_equal(f[sample],flags(z[sample],True))
        checked += len(p)
        if kind=='L':
            f[:,:,[0,1,3,4]] = False
            calls[:,2] |= f.any((1,2))
        else:
            calls[:,0] |= f[:,:,[0,3]].any((1,2))
            calls[:,1] |= f[:,:,[1,2,4,5]].any((1,2))
        bytype[:, 'HFL'.index(kind)] |= f.any((1,2))
        for c,r in np.argwhere(f[0]):
            wins.append([name,int(c),int(r),z[0,:,c].tolist()])
    result = dict(counts=counts,wins=wins,checked=checked)
    for name,x in [('endpoints',calls),('types',bytype)]:
        result[name] = [x[0].astype(int).tolist(),x[1:2000].sum(0).tolist(),
                        x[2000:].sum(0).tolist()]
    print(result,perf_counter()-start)
    (OUT/'short.json').write_text(json.dumps(result)+'\n')


if __name__=='__main__':
    main()
