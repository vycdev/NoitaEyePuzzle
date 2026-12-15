"""Reproduce the exposed structural observations. No search for letters or keys."""
import math
from collections import Counter, defaultdict
from itertools import combinations
from local825 import OUT
from data815 import L, CORE, model, physical, stream, inputs, CELLS
from packets import Case, WINDOW, SEED
from screen import scan, cost_check, score, save
from search import positions, extract, cap, verify
from run import Timer, menu
import vector


def pattern(row):
    d = {}
    return tuple(d.setdefault(x,i) for i,x in enumerate(row))


def links(ct,core=CORE):
    return [tuple(i for i in range(28) if ct[p][c+i]==ct[p][c-1]) for p,c in core]


def boundary(ct):
    rows = extract(ct, WINDOW,39)
    groups = []
    for left in range(12):
        kinds = defaultdict(list)
        for k,r in enumerate(rows):
            kinds[pattern(r[11-left:])].append(k)
        for i,j in combinations(range(4),2):
            a,b = rows[i][11-left:], rows[j][11-left:]
            assert (pattern(a)==pattern(b))==(len(set(a))==len(set(b))==len(set(zip(a,b))))
        groups.append(list(kinds.values()))
    sig = links(ct)
    assert len(groups[0])==1 and len(groups[1])==len(set(sig))
    return dict(links=sig,groups=groups)


def marks(rows,alt):
    # limits.so exposes W815 search4 with two independent completion procedures.
    # limits.lib.check sets the per-process budget before the identical search.
    import limits
    from ctypes import c_int, c_char_p, POINTER
    f = limits.lib.search4
    f.argtypes = [c_char_p,c_int,c_int,c_int,c_int,c_int]+[POINTER(c_int)]*4
    f.restype = c_int
    arg = b''.join(rows)
    n = len(rows[0])
    limits.lib.check(arg,n,alt,2,(c_int*4)())
    size = 1024
    result = []
    while True:
        buf = (c_int*(size*4))()
        counts = (c_int*6)()
        k = f(arg,n,alt,2,len(result),size,(c_int*4)(),(c_int*4)(),buf,counts)
        result.extend(tuple(buf[i:i+4]) for i in range(0,4*k,4))
        if k<size:
            assert counts[5]==len(result)==len(set(result))
            return sorted(result),list(counts)


def observations(ct,full=False):
    a = scan(ct,0,full,full)
    b = scan(ct,1,full,full)
    assert a==b
    for alt in (0,1):
        cost_check(ct,a,alt)
    assert len(a[1])==1 and a[1][0][0]==CORE
    data = {}
    for n in (35,39):
        windows = [(w,extract(ct,w,n)) for w in positions(ct,CORE,n)]
        stats = []
        if n==39:
            for w,rows in windows:
                m,counts = marks(rows,0)
                other,c2 = marks(rows,1)
                assert m==other and counts[0]==c2[0]
                if full:
                    for cuts in m:
                        verify(rows,cuts)
                stats.append([w,counts[0],m])
        data[n] = stats
    return dict(scan=a,score=score(a),starts=data[39],boundary=boundary(ct))


def run():
    t = Timer()
    h = inputs()
    save('inputs', h)
    d = L.D
    prev = None
    tests = []
    for mode in ('labels','heads'):
        for i in range(8):
            rng = stream(SEED,'invariance',mode,i)
            if mode=='heads':
                deck = rng.sample(d[:74],74)+d[74:]
                names = [deck[d.index(x)] for x in range(83)]
                assert deck[74:]==d[74:]
            else:
                names = rng.sample(range(83),83)
                deck = [names[x] for x in d]
            # Both comparisons are also checked by moving practice cards.
            case = Case(*CELLS[i%4],i)
            tx = case.text(('free','related')[i//4])
            a,b = model.encode(tx,case.key),physical(tx,case.key,deck)
            assert all([names[x] for x in r[1:]]==s[1:] for r,s in zip(a,b))
            assert scan(a,1)==scan(b,0)
            rows = [[r[0]]+[names[x] for x in r[1:]] for r in L.EYES]
            obs = observations(rows if mode=='labels' else L.EYES)
            if mode=='heads':
                # The eye statistic takes no deck. Also test the induced renaming.
                assert scan(rows,0)==scan(rows,1)==obs['scan']
            assert prev is None or obs==prev
            tests.append((mode,i,sum(len(m) for w,k,m in obs['starts']),obs['score']['hard']))
            prev = obs
    eye = observations(L.EYES,True)
    assert prev==eye
    front = {}
    for n in (35,39):
        windows = [(w,extract(L.EYES,w,n)) for w in positions(L.EYES,CORE,n)]
        front[n] = vector.frontier(windows)
    grid = menu()
    grid['cuts39'] = [math.comb(4,j)*math.perm(39,j) for j in range(5)]
    for summary in front.values():
        del summary['examples']
    eye['starts'] = [(w,k,len(m)) for w,k,m in eye['starts']]
    save('eye',dict(**eye,comparisons=tests,menu=grid,frontiers=front,timing=t.end()))
    print(eye['scan'],eye['boundary'],tests,t.end())


if __name__=='__main__':
    cap()
    run()
