"""Supplied maps test the six-excerpt implication. No Eye fitting."""
from openings import *
from controls import matrix


def constraints(letters,slots,route):
    shape=letters.shape
    d=np.eye(27,dtype=np.int16)[letters].reshape(*shape[:2],108)
    s=np.eye(82,dtype=np.int16)[slots]
    if route=='a':
        base=(d[1:]-d[:1]).reshape(-1,108).T%3
        out=(s[1:]-s[:1]).reshape(-1,3,82)%3
        u=kernel(base)
    else:
        # A chain of differences instead of a star.
        base=np.diff(d,axis=0).reshape(-1,108).T%3
        out=np.diff(s,axis=0).reshape(-1,3,82)%3
        u=dependencies(base)
    h=u.astype(int) @ out.reshape(-1,246)
    return (h%3).reshape(-1,82)


def forced(h):
    rows=kernel(h).T
    return [(i,j) for i in range(len(rows)) for j in range(i)
            if np.array_equal(rows[i],rows[j])]


def run():
    rng=random.Random(751)
    cpu=time.process_time()
    count=0
    for lang,space,text in corpus('a'):
        for prefix in (6,7,8):
            data=[list(text[i:i+120]) for i in rng.sample(range(len(text)-119),6)]
            for j in (1,2,4,5):
                data[j][:4*prefix]=data[j//3*3][:4*prefix]
            raw=b''.join(bytes(r) for r in data)
            x=np.array(data).reshape(6,30,4)
            names=np.array([rng.sample(range(27),27) for _ in range(4)])
            inp=T3[names[np.arange(4),x]].reshape(6,30,12)
            mix=matrix(rng,12)
            k=np.array(rng.choices(range(3),k=360)).reshape(30,12)
            dup=rng.randrange(81)
            perm=rng.sample(range(82),82)
            z=(inp @ mix.T+k)%3
            k[0,:4]=(k[0,:4]+T4[dup]-z[0,0,:4])%3
            out=((inp @ mix.T+k)%3).reshape(6,30,3,4) @ [27,9,3,1]
            assert all(out[i,0,0]==dup for i in (0,1,2))
            out[1,0,0]=81
            y=np.array(perm)[out]
            values=T4[np.minimum(80,p.inverse(perm))].copy()
            values[perm[81]]=T4[dup]
            assert np.array_equal(values[y].reshape(6,30,12),(inp @ mix.T+k)%3)
            groups=[]
            for route in 'ab':
                eq=Equality(route,raw,y)
                pairs=eq.patterns((0,1,2))
                trials,hist=eq.histogram([[0,120,240]],pairs)
                assert trials==9 and sum(hist)>0
                cons=[eq.rules[i,j].get(eq.same(120*i,120*j)) for i,j in itertools.combinations(range(6),2)]
                allow=combine(cons)
                assert allow and allow[0]==card(perm[dup],perm[81])
                h=constraints(x,y,route)
                assert not np.any((h @ values)%3)
                assert all({i,j}=={perm[dup],perm[81]} for i,j in forced(h))
                groups.append((pairs,hist,reduce_a(h)[0].tobytes()))
            assert groups[0]==groups[1]
            count+=1
    # Contradiction: equal inputs but two distinct slot merges forced.
    y=np.zeros((2,30,3),int)
    y[0,0,0]=1
    y[0,1,1]=2
    for route in 'ab':
        h=constraints(np.zeros((2,30,4),int),y,route)
        assert set(forced(h))=={(1,0),(2,0),(2,1)}
        eq=Equality(route,bytes(240),y)
        assert (1<<30)-1 not in eq.rules[0,1]
    a,b=[json.loads((OUT/('openings_'+r+'.json')).read_text()) for r in 'ab']
    assert a['rows']==b['rows'] and len(a['rows'])==16
    assert all(t[0][3]==0 for _,_,_,t in a['rows'])
    save('opening_plants',dict(plants=count,contradictions=2,cells=len(a['rows']),
                               cpu=time.process_time()-cpu))
    print(count,a['cpu'],b['cpu'])


if __name__=='__main__':
    run()
