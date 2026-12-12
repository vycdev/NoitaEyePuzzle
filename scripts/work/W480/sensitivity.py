"""Follow-up 6. Common permutations of chart ranks versus substitutions before ranking."""
from math import factorial
from short import tables
from screen import OUT, SEED, np, read, trie, windows, lengths, json, perf_counter


def stop(x):
    if len(x)==1 or x[0]==x[1]:
        return 1
    direction = x[0]<x[1]
    for i in range(2,len(x)):
        if x[i]==x[i-1] or (x[i-1]<x[i])!=direction:
            return i
    return len(x)


def main():
    start = perf_counter()
    rng = np.random.default_rng(SEED)
    sub = np.array([np.arange(83)]+[rng.permutation(83) for _ in range(1999)])
    h = tables()
    val = h[1].argsort(-1)
    o = np.arange(24)%2
    v = val[o,np.arange(24)]
    z = h[:,o,v][None,:,:]
    assert lengths(z,24)[0,1,1]==24 and lengths(z,24)[0,2,1]<24
    x = next(i for i in range(83) if h[1,0,i]!=h[1,1,i])
    r = h[:,[0,1],[x,x]][None,:,:]
    assert lengths(r,1).max()==1 and lengths(r,2)[0,1].max()==2
    t = read()
    result = {}
    scores = {}
    for key,rows in windows(t,trie(t)):
        reps = []
        scans = []
        for name,w in rows.items():
            v,o = np.array(w).T
            limit = next((i for i,x in enumerate(v) if x in v[:i]),len(w))
            pre = h[:2,o,sub[:,v]].transpose(1,0,2)
            post = sub[:,h[:2,o,v]]
            modes = np.stack([lengths(z,len(w)) for z in (pre,post)])
            check = np.array([[stop(x) for x in z] for z in post.tolist()])
            assert np.array_equal(check,modes[1].max(-1))
            reps.append(np.stack([np.minimum(modes,limit),modes]))
            scans.append(lengths(h[:,o,v][None,:,:],len(w))[0])
        score = np.minimum.reduce(reps)
        observed = np.minimum.reduce(scans)
        scores[key] = score
        result[key] = observed.tolist()
    def summary(m):
        return dict(observed=int(m[0]),tail=int((m>=m[0]).sum()),
                    distribution=np.bincount(m[1:]).tolist())
    out = {}
    for name,prefix in [('heads','H'),('forks','F'),('all','')]:
        both = np.max([x for k,x in scores.items() if k.startswith(prefix)],axis=(0,4,5))
        out[name] = [[summary(m) for m in condition] for condition in both]
    K = sum(k.startswith('H') and int(k[1:3].split('.')[0])>=12 for k in result)
    F = sum(k.startswith('F') for k in result)
    out['union_bound'] = 4*(K/factorial(12)+F/factorial(24))
    raw = np.array(list(result.values()))
    out['maxima'] = raw.max(0).tolist()
    print(out,perf_counter()-start)
    out['observed'] = result
    (OUT/'sensitivity.json').write_text(json.dumps(out)+'\n')


if __name__=='__main__':
    main()
