from common import *
from itertools import combinations
import random

def exact(bodies,free,n=83,target=27,cap=5,seconds=20,tickets=2):
    # Generate rows on demand using pair graph, never given the planted solution.
    deadline=time.monotonic()+seconds
    adj=[set() for _ in range(n)]
    for c in menu(bodies,free,n,2,tickets):
        if c>=128:
            x,y=labels(c)
            adj[x].add(y)
            adj[y].add(x)
    seen=set()
    counts=Counter()
    def dfs(left,slots):
        counts['nodes']+=1
        if not left:
            return [] if not slots else None
        if slots<=0 or len(left)>slots*cap or len(left)<slots:return
        if len(left)==slots:return [[x] for x in sorted(left)]
        if (left,slots) in seen:return
        order=sorted(left,key=lambda i:(len(adj[i]&left),i))
        x=order[0]
        choices=[j for j in order if j in adj[x]]
        largest=min(cap,len(choices)+1,len(left)-slots+1)
        smallest=max(1,len(left)-(slots-1)*cap)
        for k in range(largest,smallest-1,-1):
            for tail in combinations(choices,k-1):
                counts['rows']+=1
                if time.monotonic()>deadline: raise TimeoutError
                if any(a not in adj[b] for a,b in combinations(tail,2)):continue
                row=[x,*tail]
                if not all(pads(b,row,free,tickets) for b in bodies): continue
                sol=dfs(left.difference(row),slots-1)
                if sol is not None:return [row]+sol
        seen.add((left,slots))
    try:
        witness=dfs(frozenset(range(n)),target)
        status='SAT' if witness is not None else 'UNSAT'
    except TimeoutError:
        witness=None
        status='UNKNOWN'
    return dict(status=status,cover=witness,counts=counts)

def planted(seed,free):
    rng=random.Random(seed)
    names=list(range(83))
    rng.shuffle(names)
    sizes=[1,2,3,4,5]*5+[4,4]
    cover=[[names.pop() for _ in range(s)] for s in sizes]
    bodies=[]
    for length in LENGTHS:
        pools=[[] for row in cover]
        word=[]
        for i in range(length):
            j=rng.randrange(27)
            if not pools[j]:
                pools[j]=cover[j]*2
                rng.shuffle(pools[j])
                if free and not any(x in cover[j] for x in word):
                    pools[j]=pools[j][rng.randrange(len(pools[j])):]
            word.append(pools[j].pop())
        bodies.append(word)
    return bodies,cover

def controls():
    out=[]
    for i in range(24):
        start=time.monotonic()
        f=i%2
        seed=595000+i
        b,cover=planted(seed,f)
        verify(b,cover,f)
        # Test each planted row with the compiled checker on its own alphabet.
        for row in cover:
            sub=[[row.index(x) for x in w if x in row] for w in b]
            assert encode(range(len(row))) in menu(sub,f,len(row))
        res=exact(b,f)
        assert res['status']=='SAT'
        verify(b,res['cover'],f)
        out.append(dict(seed=seed,free=f,digest=signature(b),planted=cover,**res,seconds=time.monotonic()-start))
        print(i,res['status'],res['counts'],flush=True)
        save('plants',out)

def eye():
    b=physical_bodies()
    csv_bodies_cache=csv_bodies()
    assert b==csv_bodies_cache
    for f in (0,1):
        start=time.monotonic()
        res=exact(b,f)
        print(f,res,flush=True)
        if res['cover']:res['padded']=verify(csv_bodies(),res['cover'],f)
        else:
            # Second exact decision via forced rows on CSV under the zero cut.
            assert f==0
            singles=[]
            for x in range(83):
                for y in range(83):
                    if x==y:continue
                    if all(all(w[i:i+4].count(x)<=2 and w[i:i+4].count(y)<=2
                               for i in range(0,len(w),4))
                           for w in ([a for a in body if a in (x,y)] for body in csv_bodies_cache)):
                        break
                else: singles.append(x)
            assert len(singles)+(83-len(singles)+4)//5>27
            res['forced']=singles
        codes=menu(b,f)
        res.update(sizes=stats(codes),sha=hashlib.sha256(codes).hexdigest(),
                   body=signature(b),seconds=time.monotonic()-start)
        assert not res['cover'] or all(encode(row) in codes for row in res['cover'])
        with open(BULK/f'arm{f}','wb') as output:
            codes.tofile(output)
        print(res['sizes'],res['seconds'],flush=True)
        save(f'arm{f}',res)

if __name__=='__main__':
    if sys.argv[1]=='plants':controls()
    else:
        eye()
