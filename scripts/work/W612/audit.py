"""Independent checks by boundary residues, graph floods and literal tiny shuffles."""
from check import (load, save, OUT, rng, stocks, solve, LENGTHS, signature, A,
                   json, chain, combinations, permutations, lru_cache, Counter, time)
from itertools import product
from statistics import median

def residues(w,row,t):
    positions={a:[] for a in row}
    j=0
    for a in w:
        if a in positions:
            positions[a].append(j)
            j+=1
    m=t*len(row)
    ok=set(range(m))
    for ix in positions.values():
        for start,end in zip(ix,ix[t:]):
            ok.intersection_update((-p)%m for p in range(start+1,end+1))
    return ok

def group_list(edges,n=83):
    groups=[]
    unseen=set(range(n))
    while unseen:
        part={min(unseen)}
        while True:
            new=part|{a for x,y in edges if x in part or y in part for a in (x,y)}
            if new==part:break
            part=new
        unseen-=part
        groups.append(sorted(part))
    return groups

def check_eye():
    b,cores,covers=load()
    d=json.loads((OUT/'sparse.json').read_text())
    rows=json.loads(A.read_text())['rows']
    # Use the distinct forward map, expanded with the left-leg signature.
    for c,r in zip(cores,rows):
        forward=dict(r['forward_map'])
        first=list(dict.fromkeys(x for x,y in c))
        assert [(first[i],forward[first[i]]) for i in r['core_signature']]==c
    for j,cover in enumerate(covers):
        for h,row in enumerate(cover):
            for k,w in enumerate(b):
                assert min(residues(w,row,1 if h<24 else 2))==d['cuts'][j][h][k]
        pairs={(x,y) for row in cover for x in row for y in row}
        alt=[[i for i,p in enumerate(c) if p not in pairs] for c in cores]
        assert alt==d['offsets'][j] and all(alt)
    assert d['max_exact']==0 and d['minimum_blockers']==[1<<i for i in range(18)]
    r=json.loads((OUT/'free.json').read_text())
    sizes=json.loads((OUT/'sizes.json').read_text())
    masks=[1<<i for i in range(18)]+[2**18-1]
    obs=cores+[list(chain(*cores))]
    for m,c,size in zip(masks,obs,sizes['observed']):
        groups=group_list(c)
        assert max(map(len,groups))==size
        fail=r['tests'][str(m)]
        row=fail['conflict']
        assert row in groups
        assert len(row)>5 or any(not residues(w,row,2) for w in b)
    for row,cuts in zip(r['tests']['0']['cover'],r['tests']['0']['cuts']):
        assert all(cut in residues(w,row,2) for w,cut in zip(b,cuts))
    assert r['feasible']=={'0':1}
    for i,expected in enumerate(sizes['controls']):
        g=rng('rename',i)
        renamed=[]
        for c in cores:
            left=list(range(83));right=left.copy()
            g.shuffle(left);g.shuffle(right)
            renamed.append(list(zip(map(left.__getitem__,[x for x,y in c]),
                                    map(right.__getitem__,[y for x,y in c]))))
        assert expected==[max(map(len,group_list(c))) for c in renamed+[list(chain(*renamed))]]
    print('control sizes',[(min(x),median(x),max(x)) for x in zip(*sizes['controls'])])

def partitions(n):
    if n==0:
        yield ()
        return
    for p in partitions(n-1):
        yield p+((n-1,),)
        for i in range(len(p)):
            yield p[:i]+(p[i]+(n-1,),)+p[i+1:]

@lru_cache(None)
def decks(row):
    return set(permutations(row*2))

def literal(w,row):
    word=tuple(x for x in w if x in row)
    m=2*len(row)
    for start in range(m):
        for j in range(-start,len(word),m):
            part=word[max(j,0):j+m]
            q=max(0,-j)
            if not any(block[q:q+len(part)]==part for block in decks(row)):break
        else:return True
    return False

def tiny():
    parts=list(partitions(6))
    assert len(parts)==len(set(parts))==203
    totals=Counter()
    for i in range(48):
        g=rng('tiny',i)
        b=[[g.randrange(6) for _ in range(9)] for _ in range(3)]
        allowed={row for k in (1,2,3) for row in combinations(range(6),k)
                 if all(literal(w,row) for w in b)}
        for slots in (2,3):
            covers=[p for p in parts if len(p)==slots and all(r in allowed for r in p)]
            merged=[{(a,b) for row in p for a in row for b in row} for p in covers]
            for eq in parts:
                edges=[(a,b) for row in eq for a,b in zip(row,row[1:])]
                ok=any(set(edges)<=m for m in merged)
                test=solve(b,edges,6,slots,3)
                totals[test['reason']]+=1
                assert ok==(test['cover'] is not None)
                if ok:
                    assert tuple(sorted(tuple(sorted(r)) for r in test['cover'])) in covers
    print('tiny',totals)
    return totals

def plants():
    out=[]
    for i in range(24):
        g=rng('plant',i)
        signs=list(range(83));signs.remove(66)
        g.shuffle(signs)
        cover=[[66]]+[[signs.pop() for _ in range(k)] for k in [2,3,4,5]*4+[2]*8+[5]*2]
        assert not signs and len(cover)==27
        # Same latent prefix with each pool visited once, fresh stock each panel.
        schedule=list(range(1,27));g.shuffle(schedule)
        b=[]
        for length in LENGTHS:
            streams=[]
            for row in cover:
                stream=[]
                while len(stream)<length+2*len(row):
                    deck=row*2
                    g.shuffle(deck)
                    stream.extend(deck)
                streams.append(stream[g.randrange(2*len(row)):])
            path=[0]+schedule+[g.randrange(27) for _ in range(length-27)]
            b.append([streams[j].pop(0) for j in path])
        assert set(chain(*b))==set(range(83))
        edges=[(x,y) for a in b[1:] for x,y in zip(b[0][:27],a[:27])]
        stocks(b,cover)
        res=solve(b,edges)
        w=res['cover']
        stocks(b,w)
        assert all(any(x in row and y in row for row in w) for x,y in edges)
        out.append(dict(digest=signature(b),different=sum(x!=y for x,y in edges),
                        components=len(group_list(edges)),**res))
    print('plants',Counter(x['components'] for x in out))
    return out

if __name__=='__main__':
    start=time.monotonic()
    check_eye()
    save('audit',dict(tiny=tiny(),plants=plants()))
    print(time.monotonic()-start)
