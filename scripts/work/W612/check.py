"""Anonymous compatibility only. Run from repository root with python3 -B."""
import hashlib, json, random, sys, time
from pathlib import Path
from itertools import combinations, permutations, chain
from collections import Counter
from functools import lru_cache

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'scripts/work/W595'))
from common import physical_bodies,csv_bodies,pads,signature,LENGTHS
OUT=ROOT/'results/work/W612'
NAMES='E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
A=ROOT/'results/eye_passage_context_atlas_20261029/ATLAS.json'
S=ROOT/'results/work/W595/strict_list.json'
def save(name,data):
    (OUT/(name+'.json')).write_text(json.dumps(data,separators=(',',':'))+'\n')

def rng(arm,i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W612|{arm}|{i}'.encode()).digest(),'big'))

def load():
    b=physical_bodies()
    assert b==csv_bodies() and set(chain(*b))==set(range(83))
    rows=json.loads(A.read_text())['rows']
    cores=[]
    for i,r in enumerate(rows,1):
        assert r['id']==f'P{i:02}'
        x,y=[b[NAMES.index(name)][s:e] for name,(s,e) in zip(r['bodies'],r['coordinates'])]
        assert len(x)==len(y)==len(r['core_signature'])
        assert sorted(set(zip(x,y)))==list(map(tuple,r['forward_map']))
        for w in (x,y):
            d={}
            assert [d.setdefault(a,len(d)) for a in w]==r['core_signature']
        cores.append(list(zip(x,y)))
    covers=json.loads(S.read_text())['covers']
    assert len(cores)==18 and len(covers)==len(set(tuple(sorted(map(tuple,c))) for c in covers))==48
    return b,cores,covers

def phases(body,row,t):
    length=len(row)*t
    w=[x for x in body if x in row]
    good=[]
    for cut in range(length):
        count=Counter()
        for i,a in enumerate(w,cut):
            if i%length==0: count.clear()
            count[a]+=1
            if count[a]>t:break
        else:good.append(cut)
    return good

def stocks(b,cover,n=83,k=27,cap=5,sparse=False):
    assert len(cover)==k and sorted(chain(*cover))==list(range(n))
    out=[]
    for i,row in enumerate(cover):
        t=1 if sparse and i<24 else 2
        assert 1<=len(row)<=cap
        cuts=[]
        for w in b:
            legal=phases(w,row,t)
            cut,blocks=pads(w,list(row),True,t)
            assert cut==legal[0]
            assert all(sorted(block)==sorted(list(row)*t) for block in blocks)
            stock=list(chain(*blocks))[cut:]
            for a in w:
                if a in row: assert stock.pop(0)==a
            cuts.append(cut)
        if sparse and i>=24:assert len(row)==5 and not all(phases(w,row,1) for w in b)
        out.append(cuts)
    return out

def mismatches(cover,cores):
    label={a:i for i,row in enumerate(cover) for a in row}
    return [[j for j,(a,b) in enumerate(c) if label[a]!=label[b]] for c in cores]

def components(edges,n):
    p=list(range(n))
    def root(a):
        while p[a]!=a:a=p[a]
        return a
    for a,b in edges:p[root(a)]=root(b)
    rows={}
    for i in range(n):rows.setdefault(root(i),[]).append(i)
    return list(map(tuple,rows.values()))

def solve(b,edges,n=83,k=27,cap=5):
    rows=sorted(components(edges,n),key=lambda r:(-len(r),r))
    stats=Counter()
    def result(reason,witness=None,conflict=None):
        return dict(reason=reason,cover=witness,conflict=conflict,counts=stats,largest=len(rows[0]))
    @lru_cache(None)
    def legal(row):
        stats['tested']+=1
        return all(phases(w,row,2) for w in b)
    for row in rows:
        if len(row)>cap:return result('size',conflict=row)
        if not legal(row):return result('stock',conflict=row)
    @lru_cache(None)
    def branch(left,slots):
        stats['nodes']+=1
        if not left:return [] if not slots else None
        if len(left)<slots or sum(map(len,left))>slots*cap:return None
        if len(left)==slots:return list(left)
        pivot,*tail=left
        for size in range(min(cap-len(pivot),len(left)-slots),-1,-1):
            for more in combinations(tail,size):
                union=pivot+tuple(chain(*more))
                if len(union)>cap or not legal(union):continue
                answer=branch(tuple(a for a in tail if a not in more),slots-1)
                if answer is not None:return [union]+answer
    witness=branch(tuple(rows),k)
    return result('sat' if witness is not None else 'partition',witness)

def sparse(b,cores,covers):
    cuts=[stocks(b,c,sparse=True) for c in covers]
    errors=[mismatches(c,cores) for c in covers]
    ok=[sum(1<<j for j,e in enumerate(errors) if not e[i]) for i in range(18)]
    masks=[(1<<48)-1]
    hist=Counter()
    best=0
    blocking=[]
    for m in range(1,1<<18):
        low=m&-m
        hit=masks[m-low]&ok[low.bit_length()-1]
        masks.append(hit)
        size=bin(m).count('1')
        if hit:
            hist[size]+=1
            best=max(best,size)
        elif not blocking or size<=bin(blocking[0]).count('1'):
            if blocking and size<bin(blocking[0]).count('1'):blocking=[]
            blocking.append(m)
    save('sparse',dict(cuts=cuts,offsets=errors,feasible_nonempty=hist,max_exact=best,
                       minimum_blockers=blocking))
    print('sparse',best,blocking[:20],Counter(sum(map(len,e)) for e in errors))

def unrestricted(b,cores,empty):
    full=(1<<len(cores))-1
    tests={}
    good=set()
    bad=set()
    def run(m):
        edges=list(chain(*(c for i,c in enumerate(cores) if m>>i&1)))
        r=tests[m]=solve(b,edges)
        if r['cover'] is not None:
            r['cuts']=stocks(b,r['cover'])
            assert not any(mismatches(r['cover'],[edges]))
            good.add(m)
        else:bad.add(m)
    tests[0]=dict(reason="sat",largest=1,cover=empty,cuts=stocks(b,empty))
    good.add(0)
    run(full)
    for i in range(18):run(1<<i)
    hist=Counter()
    for m in range(full+1):
        if any(m&x==x for x in bad):continue
        if not any(m&x==m for x in good):run(m)
        if m not in bad:hist[bin(m).count('1')]+=1
    print('unrestricted',hist,[(m,r['reason'],r['largest']) for m,r in tests.items()][:25])
    save('free',dict(tests=tests,feasible=hist,max_exact=max(hist)))

def sizes(cores):
    return [max(map(len,components(c,83))) for c in [*cores,list(chain(*cores))]]

def rename(cores):
    sims=[]
    for i in range(99):
        g=rng('rename',i)
        sample=[]
        for c in cores:
            u,v=list(range(83)),list(range(83))
            g.shuffle(u)
            g.shuffle(v)
            sample.append([(u[a],v[b]) for a,b in c])
        sims.append(sizes(sample))
    print('size',sizes(cores),Counter(s[-1] for s in sims))
    save('sizes',dict(observed=sizes(cores),controls=sims))

if __name__=='__main__':
    start=time.monotonic()
    b,cores,covers=load()
    print(signature(b),sum(map(len,cores)))
    sparse(b,cores,covers)
    unrestricted(b,cores,covers[0])
    rename(cores)
    print(time.monotonic()-start)
