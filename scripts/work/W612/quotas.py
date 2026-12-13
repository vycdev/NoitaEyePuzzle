"""Nonuniform ticket variants. Component lower bounds with direct completions."""
from check import *
from audit import group_list
from tight import pace
from itertools import product

B,C,_=load()

@lru_cache(None)
def projections(row):
    return [tuple(x for x in w if x in row) for w in B]

def by_boundary(w,qty):
    m=sum(qty.values())
    allowed=set(range(m))
    for x,t in qty.items():
        positions=[i for i,y in enumerate(w) if y==x]
        for a,b in zip(positions,positions[t:]):
            allowed.intersection_update((-p)%m for p in range(a+1,b+1))
            if not allowed:return set()
    return allowed

def segment(w,qty):
    m=sum(qty.values())
    legal=set()
    for cut in range(m):
        remaining=qty.copy()
        for j,x in enumerate(w,cut):
            if j%m==0:remaining=qty.copy()
            remaining[x]-=1
            if remaining[x]<0:break
        else:legal.add(cut)
    return legal

def consume(w,qty,cut):
    size=sum(qty.values())
    whole=Counter(qty)
    stream=[]
    for j in range(-cut,len(w),size):
        a=list(w[max(j,0):j+size])
        left=list((whole-Counter(a)).elements())
        start=max(0,-j)
        block=left[:start]+a+left[start:]
        assert Counter(block)==whole
        stream.extend(block)
    assert tuple(stream[cut:cut+len(w)])==w

@lru_cache(None)
def domains(row):
    good=[]
    for ts in product(range(1,5),repeat=len(row)):
        qty=dict(zip(row,ts))
        for w in projections(row):
            a=by_boundary(w,qty)
            assert a==segment(w,qty)
            if not a:break
        else:good.append(ts)
    pace()
    return good

@lru_cache(None)
def options(row,q,uniform):
    vals=[ts for ts in domains(row) if max(ts)<=q and (not uniform or min(ts)==max(ts))]
    if not vals:return None
    val=min(map(price,vals))
    return val,[ts for ts in vals if price(ts)==val]

def price(ts):
    return (sum(x>2 for x in ts),sum(max(0,x-2) for x in ts))

def solve_quota(mask,q,uniform):
    edges=list(chain(*(c for i,c in enumerate(C) if mask>>i&1)))
    rows=sorted(components(edges,83),key=lambda r:(len(r),r),reverse=True)
    assert sorted(rows)==list(map(tuple,group_list(edges)))
    info=[options(r,q,uniform) for r in rows]
    if None in info:return dict(conflict=rows[info.index(None)])
    lower=tuple(map(sum,zip(*(v for v,ts in info))))
    for trial in range(120):
        g=rng(f'quota{mask}-{q}-{int(uniform)}',trial)
        qty={}
        for r,(v,ts) in zip(rows,info):
            pick=g.choice(ts) if trial else max(ts)
            if len(r)==1:pick=(2,)
            qty.update(zip(r,pick))
        left=rows.copy()
        while len(left)>27:
            g.shuffle(left)
            left.sort(key=len)
            for x,y in combinations(left,2):
                merged=tuple(sorted(x+y))
                if len(merged)>5:continue
                local={a:qty[a] for a in merged}
                if uniform and len(set(local.values()))>1:continue
                if all(by_boundary(w,local) for w in projections(merged)):
                    left.remove(x);left.remove(y);left.append(merged)
                    break
            else:break
        if len(left)==27:
            assert sorted(chain(*left))==list(range(83)) and mismatches(left,[edges])==[[]]
            assert lower==price(qty.values())
            cuts=[]
            for row in left:
                local={a:qty[a] for a in row}
                assert 1<=min(local.values())<=max(local.values())<=q
                if uniform:assert len(set(local.values()))==1
                cell=[]
                for w in projections(row):
                    cut=min(segment(w,local))
                    consume(w,local,cut)
                    cell.append(cut)
                cuts.append(cell)
            return dict(lower=lower,trial=trial,qty=[qty[x] for x in range(83)],cover=left,cuts=cuts)
    return dict(lower=lower,unknown=True)

if __name__=='__main__':
    start=time.monotonic()
    size=json.loads((OUT/'joint.json').read_text())['0']['maximal']
    masks=sorted({m for z in map(int,size) for m in range(1,z+1) if m&z==m})
    assert len(masks)==25
    out={}
    for m in masks:
        row=out[m]=[solve_quota(m,q,u) for u in (False,True) for q in (2,3,4)]
        print(m,[r.get('lower') if not r.get('unknown') else '?' for r in row],flush=True)
        pace()
    save('quotas',out)
    print(domains.cache_info(),time.monotonic()-start)
