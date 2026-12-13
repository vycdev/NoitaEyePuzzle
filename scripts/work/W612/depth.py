"""Sensitivity of literal copies to homogeneous ticket depth and panel deletion."""
from check import *
from audit import group_list,residues
from proof import count_possible

def by_count(a,b):
    # First and last fragments together can carry 0..4 of each sign.
    # Subtract the largest possible number of complete decks.
    return max(a,b)-2*(min(a,b)//2)<=4

def subsets(b,cores):
    per=[]
    for c in cores:
        hits=[]
        for i,w in enumerate(b):
            bad=[]
            for j,(x,y) in enumerate(c):
                if x==y:continue
                a,v=w.count(x),w.count(y)
                assert by_count(a,v)==count_possible(w,x,y)
                if not by_count(a,v):bad.append((j,x,y,a,v))
            if bad:hits.append((i,bad))
        per.append(hits)
    masks=[sum(1<<i for i,bad in hits) for hits in per]
    bins=Counter()
    for m in range(512):
        bins[sum(bool(m&mask) for mask in masks)]+=1
    best=max(bins)
    winners=[m for m in range(512) if sum(bool(m&mask) for mask in masks)==best]
    k=min(bin(m).count('1') for m in winners)
    minimal=[m for m in winners if bin(m).count('1')==k]
    print('panels',masks,best,k,minimal)
    return dict(hits=per,blocked_hist=bins,best=best,smallest=minimal)

def depth(b,c,i):
    rows=group_list(c)
    assert sorted(rows)==sorted(map(list,components(c,83)))
    if max(map(len,rows))>5:return dict(oversize=max(rows,key=len))
    failures=[]
    @lru_cache(None)
    def legal(row,t):
        return all(residues(w,row,t) for w in b)
    for t in range(1,1+max(max(Counter(w).values()) for w in b)):
        fail=next((r for r in rows if not legal(tuple(r),t)),None)
        if fail:
            j=next(j for j,w in enumerate(b) if not phases(w,fail,t))
            failures.append([fail,j])
            continue
        for trial in range(100):
            g=rng('depth'+str(i),trial)
            left=rows.copy()
            while len(left)>27:
                g.shuffle(left)
                left.sort(key=len)
                for x,y in combinations(left,2):
                    r=sorted(x+y)
                    if len(r)<=5 and legal(tuple(r),t):
                        left.remove(x);left.remove(y);left.append(r)
                        break
                else:break
            if len(left)==27:
                assert sorted(chain(*left))==list(range(83)) and mismatches(left,[c])==[[]]
                cuts=[]
                for r in left:
                    assert 0<len(r)<=5
                    cut=[]
                    for w in b:
                        h,padded=pads(w,r,True,t)
                        assert h==phases(w,r,t)[0] and h in residues(w,r,t)
                        cut.append(h)
                    cuts.append(cut)
                return dict(depth=t,trial=trial,failures=failures,cover=left,cuts=cuts)
        raise RuntimeError((i,t,'need exact completion'))
    raise AssertionError

if __name__=='__main__':
    start=time.monotonic()
    b,c,_=load()
    panels=[subsets(b,c),subsets([w[1:] for w in b],c)]
    result=[depth(b,z,i) for i,z in enumerate(c,1)]
    print([x.get('depth') for x in result])
    save('depth',dict(panels=panels,results=result))
    print(time.monotonic()-start)
