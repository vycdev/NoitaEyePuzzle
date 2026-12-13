"""One-line census and a spelling-independent upper bound on whole K contexts."""
from book import source
from screen import verses,pattern,base,OUT,info,rng
from replay import tokens,read,prefix,windows
from collections import Counter,defaultdict
import time,json,itertools as it

def one(cases,rows,m):
    v=verses()
    hits=[];n=0;names=[];starts=defaultdict(list)
    for k,j,_,u in cases:
        w=v[k-1][j]
        t=pattern(w,m)[0]
        direct=tokens(w,m)
        mask=['SILM' not in word for word in w for _ in word]
        for p,i,x in windows(rows,len(t)):
            n+=1
            ok=base.code(t)==base.code(x)
            assert ok==(prefix(direct,x)==len(t))
            if ok:hits.append((j,p,i,t,x,mask))
        starts[j]=[len(row)+1-len(t) for row in rows.values()]
    menu=sum(sum(a)*sum(b)-sum(x*y for x,y in zip(a,b)) for a,b in it.permutations(starts.values(),2))
    loc=joint=qualified=0
    for (j,p,i,t,x,f),(k,q,h,s,y,g) in it.permutations(hits,2):
        if j==k or p==q:continue
        loc+=1
        eq=base.code(t+s)==base.code(x+y)
        assert eq==(prefix(t+s,x+y)==len(x+y))
        if eq:
            joint+=1;qualified+=info((t,f),(s,g))['qualifies']
    return dict(local=n,hits=len(hits),examples=[u[:3] for u in hits[:10]],menu=menu,live=loc,joint=joint,qualified=qualified)

def domains(words,m):
    # Half of each double must have the same letter as its immediate predecessor.
    slots=[(j,m and i==0) for j,w in enumerate(words) for i in range(len(w))]
    opts=[]
    for i,(j,b) in enumerate(slots):
        prev,role=slots[i-1]
        opts.append({(c,b,h) for c in words[j] for h in range(2)
                  if not h or (i and b==role and c in words[prev] and (prev!=j or words[j].count(c)>1))})
    return opts

def hall(opts,x):
    pools={}
    for s,c in zip(opts,x):
        pools[c]=pools.get(c,s)&s
    owner={}
    def dfs(g):
        seen.add(g)
        for t in sorted(pools[g]):
            if t not in owner or (owner[t] not in seen and dfs(owner[t])):
                owner[t]=g;return True
        return False
    for v in sorted(pools,key=lambda c:len(pools[c])):
        seen=set()
        if not dfs(v):return seen
    return set()

def check(w,m,x,seen):
    # Rebuild a sound superset for each challenged sign by adjacent word multisets.
    bypos=[j for j,s in enumerate(w) for _ in s]
    first=set(it.accumulate([0]+list(map(len,w))))
    def neighborhood(i):
        j=bypos[i]
        start=i in first and m==1
        z={(c,start,0) for c in set(w[j])}
        if i and start==(i-1 in first and m==1):
            a=Counter(w[j]);k=bypos[i-1]
            for c in set(w[k]):
                if a[c]>int(j==k):z.add((c,start,1))
        return z
    neighbors=set()
    for c in seen:
        neighbors.update(set.intersection(*(neighborhood(i) for i,g in enumerate(x) if c==g)))
    assert len(neighbors)<len(seen)

def exists(words,m,y,cont=None):
    counts=list(map(Counter,words))
    ids=[k for k,w in enumerate(words) for _ in w]
    codes={};rev={}
    def step(i,last=None,h=0):
        if i==len(y):return not cont or cont(rev)
        j=ids[i];s=counts[j];b=bool(m and (not i or j!=ids[i-1]));g=y[i]
        for c in s:
            if not s[c]:continue
            u=c,b
            k=1-h if last==u else 0
            token=u,k
            if g in rev and rev[g]!=token:continue
            if token in codes and codes[token]!=g:continue
            fresh=g not in rev
            codes[token]=g;rev[g]=token
            s[c]-=1
            if step(i+1,u,k):return True
            s[c]+=1
            if fresh:del rev[g];del codes[token]
        return False
    return step(0)

def allwords(cases,rows,m):
    live=[];stat=Counter()
    for n,j,w,u in cases:
        assert min(map(len,w))>=2
        s=''.join(w)
        cap=sum(min(2+m,v) for v in Counter(s).values())
        opts=domains(w,m)
        for p,i,x in windows(rows,len(s)):
            stat['tests']+=1
            if len(set(x))>cap:continue
            stat['diversity']+=1
            seen=hall(opts,x)
            if seen:
                check(w,m,x,seen)
                continue
            stat['hall']+=1
            if exists(w,m,x):live.append((j,p,i,w,x))
    print(stat,len(live),flush=True)
    total=hits=0
    for (j,p,i,w,x),(k,q,h,v,y) in it.permutations(live,2):
        if j==k or p==q:continue
        total+=1
        a={r for r,z in zip(x,[w0 for w0 in w for _ in w0]) if 'SILM' not in z}
        if sum(r in x for r in y)<4 or sum(r in a and 'SILM' not in z for r,z in zip(y,[s for s in v for _ in s]))<2:continue
        hits+=exists(w,m,x,lambda D:exists(v,m,y,lambda F:
              all((g==r)==(c==d) for g,c in D.items() for r,d in F.items())))
    return dict(counts=stat,local=len(live),pairs=total,qualified=hits)

def main():
    import resource
    resource.setrlimit(resource.RLIMIT_CPU,(600,600))
    start=time.monotonic();cases=source()[0];rows=read()
    report={}
    for m in range(2):
        for i in range(1,25):
            r=rng('context'+str(m),i)
            w=r.choice(cases)[2]
            ww=[''.join(r.sample(word,len(word))) for word in w]
            t=pattern(ww,m)[0]
            key=dict(zip(dict.fromkeys(t),r.sample(range(83),83)))
            x=[key[c] for c in t]
            assert not hall(domains(w,m),x) and exists(w,m,x)
        report['lines'+str(m)]=one(cases,rows,m)
        print(report,flush=True)
        report['whole'+str(m)]=allwords(cases,rows,m)
    report['seconds']=time.monotonic()-start
    (OUT/'contexts.json').write_text(json.dumps(report,indent=1)+'\n')

if __name__=='__main__':main()
