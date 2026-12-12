"""Refine PP projections without selecting a rank map or assigning rank values."""
from itertools import product,combinations
import json
from time import perf_counter
from private import conflict, constraints, direct, t

S = range(30)
allmask = (1<<30)-1


def tables(a,b):
    proj = [[0,0,0] for _ in range(83)]
    for p,q,r in product(S,repeat=3):
        m = proj[(p+a*q+b*r)%83]
        m[0] |= 1<<p
        m[1] |= 1<<q
        m[2] |= 1<<r
    return proj


def projection(c,proj):
    dom = [allmask]*len(c)
    for k in range(33,len(c)):
        m = proj[c[k]]
        for j,h in zip((k,k-4,k-33),m):
            dom[j] &= h
            if not dom[j]:
                return False
    return True


def alternative(c,a,b):
    # For p in [0,29], the other two signed terms span a whole interval.
    w = (1,a,b)
    lo = [29*(sum(min(0,y) for y in w)-min(0,x)) for x in w]
    ref = []
    for h in range(3):
        ref.append([sum(1<<j for j in S if (v-w[h]*j-lo[h])%83<=58) for v in range(83)])
    return ref


def second(c,ref):
    for k in range(len(c)-1,-1,-1):
        m = ref[0][c[k]] if k>=33 else allmask
        if 33<=k+4<len(c):
            m &= ref[1][c[k+4]]
        if k+33<len(c):
            m &= ref[2][c[k+33]]
        if not m:
            return False
    return True


def check_plant(a,b,idx,table,ref):
    for lang,text in enumerate(t.base558.verse()):
        rd = t.rng('Late',2*idx+lang)
        u,v = rd.randrange(1,83),rd.randrange(83)
        for _ in range(10000):
            j = rd.randrange(len(text)-134)
            p = text[j:j+135]
            z = t.transform(p,('P',a,b),enc=True)
            c = [(x-v)*pow(u,-1,83)%83 for x in z]
            if t.base558.legal(c):
                break
        assert t.base558.legal(c)
        assert projection(z,table) and second(z,ref)
        assert not conflict(constraints(z,'PP',a,b),S,len(z))
        assert not direct(z,'PP',a,b,S,0,len(z))


def main():
    start = perf_counter()
    x = t.base558.packet()[2]
    base = json.loads((t.DEST/'affine.json').read_text())['metrics']
    k = list(combinations(range(1,41),2)).index(t.D)
    stats = []
    for i,(_,a,b) in enumerate(t.M[4:]):
        table = tables(a,b)
        ref = alternative(None,a,b)
        check_plant(a,b,i,table,ref)
        full = [[0]*10 for _ in range(2)]
        both = [0,0]
        for u,v in product(range(1,83),range(83)):
            zz = [[(u*y+v)%83 for y in c] for c in x]
            count = [0,0]
            for z in zz:
                ok = projection(z,table)
                assert ok==second(z,ref)
                if ok:
                    count[0] += 1
                    fail = conflict(constraints(z,'PP',a,b),S,len(z))
                    assert fail == direct(z,'PP',a,b,S,0,len(z))
                    count[1] += int(not fail)
            for h,n in enumerate(count):
                full[h][n] += 1
            tails = [c[66:] for c in zz]
            ok = all(projection(z,table) for z in tails)
            assert ok==all(second(z,ref) for z in reversed(tails))
            if ok:
                both[0] += 1
                valid = all(not conflict(constraints(z,'PP',a,b),S,len(z)) for z in tails)
                assert valid==all(not direct(z,'PP',a,b,S,0,len(z)) for z in reversed(tails))
                both[1] += int(valid)
        assert both[0]==base[i+4][1][k] and full[0][9]==base[i+4][0][k]
        stats.append([full,both])
        print(a,b,full,both,flush=True)
    secs = perf_counter()-start
    print(secs)
    (t.DEST/'late.json').write_text(json.dumps(dict(metrics=stats,seconds=secs))+'\n')


if __name__=='__main__':
    main()
