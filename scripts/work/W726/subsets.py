"""Follow-up 2: exact propagation boundaries on the Boolean lattice.

A 19th bit requests R.  Each cell is the first open depth. Write frontiers
rather than the full arrays. The lower frontier, evaluated by max over all
contained masks, reproduces the array. Dually the upper frontier uses min.
"""
import csv
import time
import sys
from functools import lru_cache
import numpy as np
from inputs726 import OUT, traces, eye, atlas, dump, w
from closure import Trace
from check726 import Replay
from extend import boundary, surplus

ALL = (1<<18)-1
R = ALL+1
FULL = ALL|R


def requests(at,mask):
    return [p for i,a in at.items() if mask & (1<<min(18,i-1)) for p in a]


def spread(a,up):
    """Subset max (or superset min) transform."""
    for k in range(a.size.bit_length()-1):
        m = a.reshape(-1,2,1<<k)
        if up:
            np.maximum(m[:,1],m[:,0],out=m[:,1])
        else:
            np.minimum(m[:,0],m[:,1],out=m[:,0])
    return a


def corners(f):
    low = (f>0)
    high = np.ones_like(low)
    for k in range(f.size.bit_length()-1):
        m = f.reshape(-1,2,1<<k)
        assert np.all(m[:,1]>=m[:,0])
        strict = m[:,1]>m[:,0]
        low.reshape(m.shape)[:,1] &= strict
        high.reshape(m.shape)[:,0] &= strict
    return list(map(int,np.flatnonzero(low))),list(map(int,np.flatnonzero(high)))


def guess(tr,at,mode):
    """Guess from surplus without R. No exclusion is taken on this basis."""
    arr = np.zeros(R,dtype=np.uint8)
    order = [9,11,15,10,14,17,6,7,8,12,16,13,3,2,4,5,1,18]
    @lru_cache(None)
    def f(mask):
        p = tr.bind(requests(at,mask))
        return boundary(tr.nclock,lambda d:surplus(tr,p,d,mode))
    def visit(a,b,i):
        if f(a)==f(b):
            if f(a):
                arr[a] = f(a)
            return
        bit = 1<<(order[i]-1)
        visit(a,b^bit,i+1)
        visit(a|bit,b,i+1)
    visit(0,ALL,0)
    print(mode,'geometric corners sampled',f.cache_info(),flush=True)
    return np.tile(spread(arr,True),2)


def solve_front(tr,ref,at,mode,f,checked):
    """Correct a monotone guess until all its extremal claims are verified."""
    f = f.copy()
    @lru_cache(None)
    def query(mask,d):
        pairs = requests(at,mask)
        result = tr.solve(tr.bind(pairs),d,mode)
        return result

    passes = 0
    while True:
        passes += 1
        lo,hi = corners(f)
        lower = np.zeros_like(f)
        upper = np.full_like(f,255)
        dirty = False
        for sign,masks in ((-1,lo),(0,hi)):
            for mask in masks:
                depth = int(f[mask])+sign
                if bool(query(mask,depth)[0]) != bool(sign):
                    fix = boundary(tr.nclock,lambda d:query(mask,d)[0])
                    assert fix<=tr.nclock
                    lower[mask] = upper[mask] = fix
                    if mode=='C' and sign==-1:
                        # If one event coincidence persists on a large face,
                        # cover the face instead of visiting all its vertices.
                        enlarged = mask
                        for bit in range(19):
                            trial = enlarged | (1<<bit)
                            if trial!=enlarged and not query(trial,depth)[0]:
                                enlarged = trial
                        upper[enlarged] = min(int(upper[enlarged]),depth)
                    dirty = True
        if not dirty:
            break
        f = np.maximum(np.minimum(f,spread(upper,False)),spread(lower,True))
    # Every certified row gets a separate equation check. Also reconstruct
    # every cell two ways, independently of the guesses and edits above.
    for sign,masks in ((-1,lo),(0,hi)):
        for mask in masks:
            d = int(f[mask])+sign
            pairs = requests(at,mask)
            r,i,v,e,t,_ = query(mask,d)
            bad,ii,vv,tt = ref.solve(pairs,d,mode)
            assert bool(bad)==bool(r)==bool(sign) and (ii,vv)==(i,v)
            assert r or tt==t
            if sign:
                lower[mask] = d+1
            else:
                upper[mask] = d
            checked.append((mask,d,r,i,v,e,t))
    assert np.array_equal(spread(lower,True),f)
    assert np.array_equal(spread(upper,False),f)
    return f,passes,query.cache_info().currsize


def report(f,at):
    # For each of the two faces, maximize counts over the maximal masks.
    out = {}
    for offset in (0,R):
        values = f[offset:offset+R]
        low,high = corners(values)
        def size(m):
            return sum(len(cl)-1 for cl in w.classes(requests(at,m|offset)))
        options = [(int(values[m]),m.bit_count(),size(m),m) for m in high]
        target = int(values[-1])
        forcing = [m for m in low if values[m]==target]
        minimum = min(m.bit_count() for m in forcing)
        changes = {}
        last = None
        for d in range(target+1):
            keep = [(n,r,m) for a,n,r,m in options if a<=d]
            best = max(keep,default=None)
            eq = max(((r,n,m) for n,r,m in keep),default=None)
            row = [best[0],eq[0],best[2],eq[2]] if best else [-1]*4
            if last!=row:
                changes[d] = row
                last = row
        out['HR' if offset else 'H'] = dict(first=target,minimum=minimum,
                witnesses=[m for m in forcing if m.bit_count()==minimum],changes=changes,
                all_equations=size(ALL),small_survivors=[int((values<=d).sum()) for d in range(5)])
    return out


def main(mode):
    start = time.monotonic()
    data = list(traces(eye()))
    at = atlas()
    g = guess(Trace(data[0][2],1),at,mode)
    print(mode,'guess',len(corners(g)[0]),len(corners(g)[1]),round(time.monotonic()-start,2),flush=True)
    results = {}
    with (OUT/f'front{mode}.tsv').open('w') as fout:
        wr = csv.writer(fout,delimiter='\t',lineterminator='\n')
        wr.writerow('trace mask d residual round inverse edges ties'.split())
        for tag,z,y in data:
            checked = []
            f,it,n = solve_front(Trace(y,z),Replay(y,z),at,mode,g,checked)
            wr.writerows((tag,*values) for values in checked)
            results[tag] = dict(report(f,at),verified=len(checked),passes=it,queries=n,
                                stronger=int((f>g).sum()),weaker=int((f<g).sum()))
            print(mode,tag,'proofs',len(checked),'queries',n,'passes',it,round(time.monotonic()-start,2),flush=True)
    dump(f'front{mode}.json',{'results':results,'seconds':round(time.monotonic()-start,3)})


if __name__=='__main__':
    main(sys.argv[1])
