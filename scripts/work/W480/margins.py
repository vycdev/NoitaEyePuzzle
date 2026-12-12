"""Follow-up 7. Exhaustive margin check with circular-order filter."""
from itertools import product, permutations
from screen import OUT, SEED, read, trie, charts, np, json, perf_counter, Counter


def check(z):
    # draw x sibling x chart x cell. Include closing edge only in replay.
    d = np.diff(z,axis=-1)
    u = d%83
    v = (-d)%83
    masks = []
    for sign,x in [(1,u),(-1,v)]:
        strict = ((x>0).all(-1)&(x.sum(-1)<83))
        replay = (sign*(np.roll(z,-1,-1)-z)<0).sum(-1)==1
        replay &= (np.diff(np.sort(z,axis=-1),axis=-1)>0).all(-1)
        assert np.array_equal(strict,replay)
        masks.append(strict)
        for k in (1,2):
            steps = (x==k).all(-1)
            assert np.array_equal(steps,(z==(z[...,:1]+sign*k*np.arange(z.shape[-1]))%83).all(-1))
            masks.append(steps)
    return np.stack(masks,-1).all(1)


def weave(a,b):
    # every cross-child choice
    p,q = np.broadcast_arrays(a[:,:,None],b[:,None,:])
    return np.stack([p,q],-1).reshape(len(a),a.shape[1]*b.shape[1],2,24)


def plants():
    for step,s in product([1,2],(1,-1)):
        z = (80+s*step*np.arange(24))%83
        a = np.r_[np.zeros(4),z[::2]].astype(int)[4:]
        b = np.r_[np.zeros(9),z[1::2][::-1]].astype(int)[9:]
        a,b = [np.tile(x,(1,2,2,1)) for x in (a,b)]
        def passes():
            return check(weave(a,b[...,::-1]))
        assert passes()[0,0,(0 if s==1 else 3)+step]
        b[0,1,:,[4,5]] = b[0,1,:,[5,4]]
        assert not passes().any()
        b[0,1,:,5] = b[0,1,:,4]
        assert not passes().any()


def main():
    start = perf_counter()
    plants()
    t = read()
    rng = np.random.default_rng(SEED)
    sub = np.array([np.arange(83)]+[rng.permutation(83) for _ in range(1999)],dtype=np.int16)
    h = charts().astype(np.int16)
    # First 2,000 are before ranking. Last 1,999 are after.
    def build(group,d):
        v,o = np.array([t[n][d:d+24] for n in group]).transpose(2,0,1)
        return np.concatenate([h[:,o,sub[:,v]].transpose(1,2,0,3),
                               sub[1:,h[:,o,v]].transpose(0,2,1,3)])
    calls = np.zeros((3999,3),bool)
    wins = []
    counts = Counter()
    passed = 0
    def add(key,z,ids):
        counts[key[0]]+=1
        if not len(ids):
            return np.zeros(3999,bool)
        f = check(z)
        hits = np.zeros(3999,bool)
        hits[ids] = f.any((1,2))
        calls[:, 'HLF'.index(key[0])] |= hits
        if hits[0]:
            wins.append([key,np.argwhere(f[0]).tolist(),z[0].tolist()])
        return hits
    ids = np.arange(3999)
    for d,g in trie(t):
        if d>=12:
            a = build([next(iter(g.values()))[0]],0)
            for k in range(d-11):
                add(f'H{d}.{k}',a[...,k:k+12],ids)
        strips = {}
        for group in g.values():
            a = build(group,d)
            for k in range(13):
                z = a[...,k:k+12]
                hits = add(f'L{d}.{group[0]}.{k}',z,ids)
                strips[group[0],k] = z,hits
        for a,b in permutations(g.values(),2):
            for i,j in product(range(13),repeat=2):
                u,x = strips[a[0],i]
                v,y = strips[b[0],j]
                ix = np.flatnonzero(x&y)
                passed+=len(ix)*4
                for s,q in product((1,-1),repeat=2):
                    add(f'F{d}.{a[0]}-{b[0]}.{i}.{j}.{s}.{q}',
                        weave(u[ix,...,::s],v[ix,...,::q]) if len(ix) else None,ix)
    result = dict(counts=counts,passed=passed,wins=wins,
                  nulls=[[x.sum(0).tolist(),int(x.any(1).sum())] for x in
                         [calls[1:2000],calls[2000:]]])
    print(result,perf_counter()-start)
    (OUT/'margins.json').write_text(json.dumps(result)+'\n')


if __name__=='__main__':
    main()
