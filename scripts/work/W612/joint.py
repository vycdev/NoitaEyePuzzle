"""Subset antichains above two tickets. Bit i corresponds to P(i+1)."""
from check import *
from audit import group_list,residues
from tight import pace

def run(b,cores,t):
    accepted={0:None}
    rejected={}
    @lru_cache(None)
    def good(row):
        return not t or all(residues(w,row,t) for w in b)
    def evaluate(mask):
        edges=list(chain(*(c for i,c in enumerate(cores) if mask>>i&1)))
        groups=components(edges,83)
        for row in sorted(groups,key=len,reverse=True):
            if len(row)>5 or not good(row):
                rejected[mask]=row
                return
        assert len(groups)>=27
        for trial in range(100):
            g=rng(f'joint{t}-{mask}',trial)
            left=groups.copy()
            while len(left)>27:
                g.shuffle(left)
                left.sort(key=len)
                for x,y in combinations(left,2):
                    union=tuple(sorted(x+y))
                    if len(union)<=5 and good(union):
                        left.remove(x);left.remove(y);left.append(union)
                        break
                else:break
            if len(left)==27:
                accepted[mask]=left
                return
        raise RuntimeError((mask,t))
    for mask in range(1,1<<18):
        x=mask
        while x and mask-(x&-x) in accepted:x-=x&-x
        if not x:evaluate(mask)
    maximal={m:r for m,r in accepted.items() if not any(
        not m>>i&1 and (m|1<<i) in accepted for i in range(18))}
    assert 0 not in maximal
    # Rebuild all inclusion boundary decisions by graph floods and padded stocks.
    for m,conflict in rejected.items():
        edges=list(chain(*(c for i,c in enumerate(cores) if m>>i&1)))
        assert list(conflict) in group_list(edges)
        assert len(conflict)>5 or (t and any(not phases(w,conflict,t) for w in b))
    for m,cover in maximal.items():
        assert sorted(chain(*cover))==list(range(83)) and len(cover)==27
        assert all(1<=len(r)<=5 for r in cover)
        assert all(m>>i&1 or err for i,err in enumerate(mismatches(cover,cores)))
        assert all(not err for i,err in enumerate(mismatches(cover,cores)) if m>>i&1)
        if t:
            for r in cover:
                assert all(pads(w,list(r),True,t) for w in b)
        pace()
    # Independent exhaustive downward closure using packed truth tables.
    length=1<<18
    all_masks=(1<<length)-1
    patterns=[all_masks//((1<<(1<<i))+1) for i in range(18)]
    feasible=impossible=0
    for m in maximal:
        bits=all_masks
        for i,col in enumerate(patterns):
            if not m>>i&1:bits&=col
        feasible|=bits
    for m in rejected:
        bits=all_masks
        for i,col in enumerate(patterns):
            if m>>i&1:bits&=~col
        impossible|=bits
    assert feasible^impossible==all_masks and bin(feasible).count('1')==len(accepted)
    hist=Counter(bin(m).count('1') for m in accepted)
    print(t,hist,len(rejected),list(maximal))
    return dict(hist=hist,maximal=maximal,minimal_bad=rejected)
if __name__=='__main__':
    start=time.monotonic()
    b,c,_=load()
    save('joint',{t:run(b,c,t) for t in (3,4,0)})
    print(time.monotonic()-start)
