import random
from core import Engine, gates, compose_gather, compose_scatter, provenance

def run():
    r = random.Random(236)
    for a in (2, 3, 27, 30):
        g = gates(a, 236000001)
        assert len(g) == (a+1)**2//2 and g == gates(a, 236000001)
    n = 83; readers = list(range(10)); f = list(range(41)); g = list(range(41,83))
    # Fixed legal permutation for the supplied-key primitive: a cycle shifting by 10.
    tc = [tuple((x-10)%n for x in range(n)) for _ in readers]
    deck = r.sample(range(n), n); inp = [r.randrange(10) for _ in range(300)]
    for kind in ('TB3','DP2','GX'):
        e = Engine(kind,deck,readers,tc,f,g,236000001)
        out, _ = e.codec(inp)
        assert e.codec(out,True)[0] == inp
        assert all(x != y for x,y in zip(out,out[1:]))
        for action in list(e.cache.values()) + tc:
            assert sorted(action) == list(range(n))
            assert compose_gather(deck,action) == compose_scatter(deck,action)
        for (h,a), u in e.cache.items(): assert all(u[x] != readers[a] for x in readers)
        pi = r.sample(range(10),10)
        relabeled = Engine(kind,deck,readers,tc,f,g,236000001,pi)
        z,_=relabeled.codec(inp); assert relabeled.codec(z,True)[0]==inp
        # Equal physical suffix synchronizes the context and leaves fixed output relabeling.
        d1 = tuple(r.sample(range(n),n)); d2 = tuple(r.sample(range(n),n))
        _,(d1,h1)=e.codec([1,2],state=(d1,(10,0)))
        _,(d2,h2)=e.codec([1,2],state=(d2,(3,10)))
        assert h1 == h2
        rel = {d1[i]:d2[i] for i in range(n)}
        a, _ = e.codec(inp[:60],state=(d1,h1)); b,_=e.codec(inp[:60],state=(d2,h2))
        assert all(rel[x] == y for x,y in zip(a,b))
    events=[{'body':0,'at':1,'tokens':[1,2,3]}, {'body':0,'at':3,'tokens':[4,5]}]
    assert provenance([8],events,[{'members':[0],'at':2,'L':2}]) == (4,2)
    print('PASS gate half including odd; legal context permutations/ejection; 3 codec roundtrips; no doubles; gather/scatter; suffix covariance; provenance overlap/overwrite')
if __name__=='__main__': run()
