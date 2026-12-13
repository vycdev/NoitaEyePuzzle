"""Anonymous frequency and forced-predecessor constraints. Follow-up H."""
from collections import Counter,defaultdict
import time,json,itertools as it,functools
import crib as c


def profile(freq):
    return tuple(sorted(freq,reverse=True))


def profiles(s):
    choices=[[(n-k,k) if k else (n,) for k in range(n//2+1)] for n in Counter(s).values()]
    d={()}
    for opts in choices:
        d={profile(x+y) for x in d for y in opts}
    # Independent check of complete product, with symmetric multiplicities.
    enumerated={tuple(sorted(it.chain.from_iterable(p),reverse=True)) for p in it.product(*choices)}
    assert d==enumerated
    return d


def exact(target,y,cut):
    freq=Counter(y)
    pred=defaultdict(set)
    for i,v in enumerate(y):
        pred[v].add(y[i-1] if i and i!=cut else None)
        if v in pred[v]: return False
    edges=[]
    for b,ps in pred.items():
        if len(ps)!=1 or None in ps: continue
        a=next(iter(ps))
        if freq[a]>=freq[b] and freq[a]+freq[b] in target:
            edges.append((a,b,freq[a]+freq[b]))
    needed=len(freq)-len(target)
    budget=Counter(target)
    # Each required multiplicity needs its own single rank or eligible edge.
    capacity=Counter(freq.values())
    capacity.update(n for a,b,n in edges)
    if any(capacity[n]<w for n,w in budget.items()): return False
    edges.sort(key=lambda e:-e[2])
    def visit(i,k,used):
        if len(edges)-i<k: return False
        if sum(v for n,v in budget.items() if n>1)<k: return False
        if k and any(budget[n]>sum(v==n and w not in used for w,v in freq.items())
                     for n in range(edges[i][2]+1, target[0]+1)): return False
        if not k: return Counter(w for z,w in freq.items() if z not in used)==+budget
        for j in range(i,len(edges)-k+1):
            a,b,n=edges[j]
            if a in used or b in used or not budget[n]: continue
            budget[n]-=1
            if visit(j+1,k-1,used|{a,b}): return True
            budget[n]+=1
        return False
    return 0<=needed and visit(0,needed,set())


def other(target,y,cut):
    # Rebuild allowable one- or two-rank groups by testing all grouped
    # runs for alternation starting with one common sign.
    labels=list(dict.fromkeys(y))
    if any(v==w for i,(v,w) in enumerate(zip(y,y[1:]),1) if i!=cut): return False
    # First reject if no group can attain a required high multiplicity.
    for n in sorted(set(target),reverse=True):
        if n<3: break
        singles=sum(y.count(w)==n for w in labels)
        pairs=0
        for b in labels:
            if y.count(b)>n//2: continue
            j=y.index(b)
            if j in (0,cut): continue
            a=y[j-1]
            if y.count(a)+y.count(b)==n and all(i not in (0,cut) and y[i-1]==a
                    for i,w in enumerate(y) if w==b): pairs+=1
        if singles+pairs<target.count(n): return False
    groups=defaultdict(list)
    for i,a in enumerate(labels):
        groups[y.count(a)].append(1<<i)
        for j in range(i):
            b=labels[j]
            n=y.count(a)+y.count(b)
            if n not in target: continue
            starters=set()
            for u,v in enumerate(y):
                if v in (a,b) and (u in (0,cut) or y[u-1] not in (a,b)):
                    starters.add(v)
            if len(starters)==1: groups[n].append((1<<i)|(1<<j))
    @functools.lru_cache(None)
    def rec(k,free):
        if k==len(target) or target[k]==1:
            return all(not (free>>j)&1 or y.count(v)==1 for j,v in enumerate(labels)) and bin(free).count('1')==len(target)-k
        return any(rec(k+1,free^g) for g in groups[target[k]] if free&g==g)
    return rec(0,(1<<len(labels))-1)


def tiny():
    n=0
    for s in ['AAABBC','AAAABB','AAABBB','AABBCC','AABCDE','AAAAAA']:
        target=profile(Counter(s).values())
        for cut in [1,3,5]:
            possible=set()
            for p in set(it.permutations(s)):
                z=c.flags(''.join(p[:cut]))+c.flags(''.join(p[cut:]))
                possible.add(tuple(c.code(z)))
            for y in it.product(range(3),repeat=6):
                result=tuple(c.code(y)) in possible
                assert exact(target,y,cut)==result==other(target,y,cut)
                n+=1
    return n


def check(s,y,cut,prof,stats,loc):
    stats['total']+=1
    if profile(Counter(y).values()) not in prof: return
    stats['hist']+=1
    target=profile(Counter(s).values())
    ok=exact(target,y,cut)
    assert ok==other(target,y,cut)
    if ok:
        stats['exact']+=1
        stats.setdefault('example',loc)


if __name__=='__main__':
    start=time.monotonic()
    packet=c.eyes()
    line=''.join(c.A+c.B)
    out=dict(tiny=tiny())
    for n in range(11):
        s=line+'Z'*n
        prof=profiles(s)
        for i in range(1,25):
            p=list(s)
            c.rng('perm'+str(n),i).shuffle(p)
            t=''.join(p)
            y=c.code(c.flags(t[:11])+c.flags(t[11:]))
            assert profile(Counter(y).values()) in prof
            target=profile(Counter(s).values())
            assert exact(target,y,11) and other(target,y,11)
        stats=out[n]=dict(profiles=len(prof),same=Counter(),split=Counter())
        for j in range(n+1):
            for kind,u,i,v,k,y in c.windows(packet,11+j,32+n-j):
                check(s,y,11+j,prof,stats[kind],[u,i,v,k,j])
        print(n,stats,flush=True)
    stats=out['wide']=Counter()
    prof=profiles(line)
    for u,x in zip(c.NAMES,packet):
        for v,y in zip(c.NAMES,packet):
            for i in range(len(x)-10):
                for j in range(len(y)-31):
                    if u==v and max(i,j)<min(i+11,j+32): continue
                    check(line,x[i:i+11]+y[j:j+32],11,prof,stats,[u,i,v,j])
    print(dict(stats),flush=True)
    out['seconds']=time.monotonic()-start
    (c.OUT/'anagrams.json').write_text(json.dumps(out,indent=1)+'\n')
