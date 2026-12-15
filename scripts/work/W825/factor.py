"""One common reference move must work at a coincident earlier edit."""
from functools import lru_cache
from collections import Counter
import resource
from itertools import combinations
import numpy as np
from local825 import OUT
from data815 import EDGES, CELLS, stream
from packets import Case, SEED
from run import Timer
from screen import save
from complete825 import candidates, row_choices

pairs = [(0,0),*combinations(range(83),2)]
moves = np.tile(np.arange(83,dtype=np.int16),(len(pairs),1))
for k,(x,y) in enumerate(pairs):
    moves[k,x],moves[k,y] = y,x


@lru_cache(None)
def possibilities(center,word,n):
    # A response can correct at most two wrong slots. When there
    # are two they must exchange with one another, as every earlier
    # reading here uses a different name.
    assert len(set(center))==len(center)
    v = moves[:,center]
    dest = np.array(word)
    def matches(z,d):
        return np.where(d<0,z>=n,z==d)
    bad = ~matches(v,dest)
    count = bad.sum(axis=1)
    ok = count<=1
    r = np.flatnonzero(count==2)
    a,b = np.nonzero(bad[r])[1].reshape(-1,2).T
    ok[r] = matches(v[r,a],dest[b]) & matches(v[r,b],dest[a])
    return int.from_bytes(np.packbits(ok),'big')


def controls():
    ct = 0
    for cell in CELLS:
        for i in range(25):
            case = Case(*cell,i,f'{SEED}/factors')
            g = stream(*case.args,'prefix')
            actions = [f(list(range(83))) for f in case.key['U']]
            common = [Counter(v).most_common(1)[0][0] for v in zip(*actions)]
            assert sorted(common)==list(range(83))
            prior = g.sample(range(83),g.randrange(6,10))
            roles = g.sample(actions,4)
            ref = tuple(roles[0].index(x) for x in prior)
            swap = tuple(j for j in range(83) if roles[0][j]!=common[j]) or (0,0)
            for u in roles[1:]:
                word = tuple(y if y<25 else -1 for y in (u.index(x) for x in prior))
                viable = possibilities(ref,word,25)
                assert viable & (1<<(8*((len(pairs)+7)//8)-1-pairs.index(swap)))
                ct+=1
    return ct


def run():
    t = Timer()
    chk = controls()
    rows,patterns,f = candidates()
    assert all(len(set(row[:11]))==11 for row in rows)
    n = len(set(rows[0][11:]))
    opts = [row_choices(row) for row in rows]
    cache = {}
    for j,(r,s) in enumerate(EDGES):
        a,b = opts[r][1],opts[s][1]
        z = np.zeros((len(a),len(b)),np.uint32)
        masks = {p[j] for p in patterns}
        f(a.ctypes.data,len(a),b.ctypes.data,len(b),sum(1<<m for m in masks),z.ctypes.data,1)
        for mask in masks:
            cache[r,s,mask] = ((z>>mask)&1).astype(bool)
    def joined(p):
        a,b,c,d,e,g = [cache[i,j,m] for (i,j),m in zip(EDGES,p)]
        for t in np.flatnonzero(c.any(0)&e.any(0)&g.any(0)):
            for k in np.flatnonzero(g[:,t]):
                for j in np.flatnonzero(e[:,t]&d[:,k]):
                    for i in np.flatnonzero(a[:,j]&b[:,k]&c[:,t]):
                        yield i,j,k,t
    def compatible(p,indices):
        ref = tuple(x if x>=0 else n+i for i,x in enumerate(opts[0][0][indices[0]]))
        options = {}
        for j,m in enumerate(p[:3],1):
            pos = (m&15).bit_length()+5
            z = opts[j][0][indices[j]]
            options[pos] = options.get(pos,-1)&possibilities(ref[:pos],z[:pos],n)
            if not options[pos]:
                return False
        return True
    stats = []
    for p in patterns:
        counts = Counter(compatible(p,x) for x in joined(p))
        stats.append([sum(counts.values()),counts[True]])
        print(stats[-1],t.end(),flush=True)
    successes,tuples,centers,table,allow = solve_full(rows,patterns,f)
    found = {p for p in successes if any(make(rows,p,q,centers,table,allow) for q in tuples(p))}
    assert len(found)==10 and all(y for p,(x,y) in zip(patterns,stats) if p in found)
    data = dict(controls=chk,retained=sum(y>0 for x,y in stats),counts=stats,verified=len(found),timing=t.end())
    save('factor',data)
    print(data)


if __name__=='__main__':
    from complete825 import solve as solve_full, make
    resource.setrlimit(resource.RLIMIT_CPU,(230,235))
    run()
