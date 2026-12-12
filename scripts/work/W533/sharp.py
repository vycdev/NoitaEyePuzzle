"""Independent length+1 certificate by source substring trie and trail split."""
from collections import Counter,defaultdict
import time
import signal
from displaced import longest
from draws import *


def connect(start,end,used,remaining,before,after):
    # peel off a path growing outwards from the fixed segment
    reverse = before<=after
    left = min(before,after)
    a = used[0] if reverse else used[-1]
    z = start if reverse else end
    pool = Counter({(v,u) if reverse else (u,v):n for (u,v),n in remaining.items() if n})
    links = defaultdict(list)
    for u,v in pool:
        links[u].append(v)
    # Ignore multiplicities in this reachability prefilter.
    sets = [{z}]
    for _ in range(left):
        sets.append({u for u,v in pool if v in sets[-1]})
    def rec(x,k):
        if x not in sets[k]:
            return False
        if not k:
            # Remaining degree imbalances are prescribed. Weak connectivity suffices.
            seen = {used[-1] if reverse else used[0]}
            while True:
                add = {q for (u,v),m in pool.items() if m and (u in seen or v in seen) for q in (u,v)}
                if add.issubset(seen):
                    return all(u in seen and v in seen for (u,v),m in pool.items() if m)
                seen.update(add)
        for y in links[x]:
            if pool[x,y]:
                pool[x,y]-=1
                found = rec(y,k-1)
                pool[x,y]+=1
                if found:
                    return True
        return False
    return rec(a,left)


def support(b,x,L,truth):
    trie = {}
    n = len(b)
    for s in range(1,n-L+1):
        node=trie
        for r in x[s:s+L]:
            node=node.setdefault(r//2,{})
        node.setdefault(-1,set()).add(tuple(z%2 for z in x[s:s+L]))
    edges=Counter(zip(b[24:],b[25:]))
    fwd,bwd=defaultdict(list),defaultdict(list)
    ranks={}
    for a,z in edges:
        fwd[a].append(z)
        bwd[z].append(a)
        ranks[a,z]=z-int(z>a)
    admitted=set()
    stats=Counter()
    def grow(path,t,d,parities,keys):
        # t is the clock of the first edge currently in path
        if not parities:
            stats['segments']+=1
            if connect(b[24],b[-1],path,edges,t-25,n-t-len(path)+1):
                admitted.update(keys)
            return
        prev=d<0
        for y in (bwd[path[0]] if prev else fwd[path[-1]]):
            k=(y,path[0]) if prev else (path[-1],y)
            j=t-1 if prev else t+len(path)-1
            if edges[k] and (ranks[k]-17*j)%2==parities[0]:
                edges[k]-=1
                grow([y]+path if prev else path+[y],t-prev,d,parities[1:],keys)
                edges[k]+=1
    def walk(t,path,node,bits):
        if len(bits)==L:
            stats['quotient']+=1
            for d in range(-15,16):
                if d==truth:
                    continue
                keys={(v+d,v) for v in range(16) if 0<=v+d<16 and 25<=t-v<=n-15-L}-admitted
                if not keys:
                    continue
                for target in node[-1]:
                    if d<0 and bits[:L+d]==target[-d:]:
                        grow(path,t,d,target[:-d][::-1],keys)
                    elif d>=0 and bits[d:]==target[:L-d]:
                        grow(path,t,d,target[L-d:],keys)
            return
        for y in fwd[path[-1]]:
            k=path[-1],y
            z=(ranks[k]-17*(t+len(bits)))%82
            if edges[k] and z//2 in node:
                edges[k]-=1
                walk(t,path+[y],node[z//2],bits+(z%2,))
                edges[k]+=1
    for t in range(25,n-L+1):
        for a in list(fwd):
            walk(t,[a],trie,())
    return sorted(admitted),stats


def study(c,r):
    w=r['wire']
    for a,b in zip(w,c['wire']):
        assert a[:25]==b[:25] and a[-1]==b[-1] and Counter(zip(a,a[1:]))==Counter(zip(b,b[1:]))
    assert hamming(w,c['wire'])==r['distance']>=199
    L=r['lower']
    u,v=c['key'][0]
    p=r['pair']
    assert p[0]-p[1]!=u-v
    y=[[0]+running.restore(x,p) for x in running.ranks(w)]
    assert emit(y,[p,0])==w
    lens=[longest(a,b) for a,b in zip(c['plain'],y)]
    assert sorted(lens)[-3]==L
    data=[support(b,x,L+1,u-v) for b,x in zip(c['wire'],c['plain'])]
    freq=Counter(pair for keys,_ in data for pair in keys)
    peak=max(freq.values(),default=0)
    print(L,lens,peak,flush=True)
    return dict(peak=peak,lens=lens,passes=peak<3,bodies=data)


def stop(*args):
    raise TimeoutError


if __name__=='__main__':
    start=time.process_time()
    signal.signal(signal.SIGPROF,stop)
    signal.setitimer(signal.ITIMER_PROF,600)
    results=[]
    try:
        for c,r in zip(generate(samples.load_books(),'development',False),read(OUT/'bridge.json')['cases']):
            results.append(study(c,r))
    except TimeoutError:
        results.append(dict(cap=True))
    signal.setitimer(signal.ITIMER_PROF,0)
    write(OUT/'sharp.json',dict(cpu=time.process_time()-start,cases=results))
