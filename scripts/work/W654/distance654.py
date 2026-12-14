"""Audit radius one against every canonical preimage. Exact rival distances."""
from global654 import solve_one, grid
from common654 import data, cpu, allmoves, solve, save, OUT, restore
from itertools import permutations, combinations
from functools import lru_cache
from collections import Counter, defaultdict
from hashlib import sha256
from math import perm
import json
import forward654, reverse654

def tail(p):
    return bytes(x for r in p['crib'] for x in r[30:])

def normalize(word,old):
    pool=iter(sorted(set(range(27))-old))
    names={x:x for x in old}
    a=bytearray()
    for x in word:
        if x not in names: names[x]=next(pool)
        a.append(names[x])
    return bytes(a)

def trialset(p,old,prior):
    templates=defaultdict(list)
    base=tail(p)
    for i,js,hits in prior['supports']:
        row=p['crib'][i]
        short=row[:js[0]]+row[js[0]+1:]
        for j in range(30,36):
            for t in range(27):
                w=base[:6*i]+bytes(restore(short,j,t)[30:])+base[6*i+6:]
                templates[normalize(w,old)].append((i,js[0],j,t))
    return templates

@lru_cache(None)
def deletions(row,d):
    return {bytes(row[j] for j in js) for js in combinations(range(6),6-d)}

@lru_cache(None)
def common(a,b):
    if a==b: return a
    for d in range(1,7):
        shared=deletions(a,d)&deletions(b,d)
        if shared: return min(shared)

@lru_cache(None)
def dp(a,b):
    if not a or not b: return 0
    if a[0]==b[0]: return dp(a[1:],b[1:])+1
    return max(dp(a[1:],b),dp(a,b[1:]))

def distance(a,b):
    return [6-len(common(a[i:i+6],b[i:i+6])) for i in range(0,54,6)]

def named(words,old):
    unused=sorted(set(range(27))-old)
    for word in sorted(words):
        new=bytes(sorted(set(word)-old))
        for sub in permutations(unused,len(new)):
            yield word.translate(bytes.maketrans(new,bytes(sub)))

def witness(p,m,w):
    q=grid(p,w)
    ans=[]
    for f in (forward654.clean,reverse654.clean):
        key=f(q['crib'],p['glyphs'],m,27)
        solve.replay(q,m,key)
        ans.append(key)
    return ans[0]

def distances(words,p,old,m):
    base=tail(p)
    hist=Counter()
    panel=Counter()
    best=None
    for w in named(words,old):
        ds=distance(base,w)
        assert sum(ds)==54-sum(dp(base[i:i+6],w[i:i+6]) for i in range(0,54,6))
        hist[sum(ds)]+=1
        panel[sum(d>0 for d in ds)]+=1
        item=(sum(ds),sum(x!=y for x,y in zip(base,w)),w)
        if best is None or item<best: best=item
    d,h,w=best
    edits=[[i//6,i%6+30,a,b] for i,(a,b) in enumerate(zip(base,w)) if a!=b]
    shared=[list(common(base[i:i+6],w[i:i+6])) for i in range(0,54,6)]
    return dict(hist=hist,panels=panel,minimum=d,hamming=h,edits=edits,shared=shared,key=witness(p,m,w))

def run():
    start=cpu()
    primary=json.loads((OUT/'primary.json').read_text())
    rows=[]
    for i,(p,r) in enumerate(data(),1):
        prior=primary['grids'][i-1]
        old={x for row in p['crib'] for x in row[:30]}
        templates=trialset(p,old,prior)
        expected={(panel,js[0],j,t) for panel,js,hits in prior['supports'] for x,j,t in hits}
        moves,_=allmoves(i,r)
        runs=[]
        rivals={}
        for j,m in enumerate(moves,1):
            try:
                words,b,t=solve_one(p,m)
            except TimeoutError:
                runs.append([j,'UNKNOWN'])
                print('cap',i,j,flush=True)
                continue
            hits={e for word in templates.keys()&words for e in templates[word]}
            assert hits==(expected if j==r['rank'] else set())
            named_count=sum(perm(27-len(old),len(set(w)-old)) for w in words)
            runs.append([j,len(words),named_count,sha256(b''.join(sorted(words))).hexdigest(),t])
            if words and j!=r['rank']:
                obj,t2=solve.timed(distances,words,p,old,m,limit=30)
                assert sum(obj['hist'].values())==named_count
                rivals[j]=obj|dict(cpu=t2)
                print('rival',i,j,named_count,obj['minimum'],obj['panels'],flush=True)
            if j%100==0: print('progress',i,j,cpu()-start,flush=True)
        rows.append(dict(pair=i,runs=runs,rivals=rivals))
        save('global.json',dict(cpu=cpu()-start,grids=rows))
        print(i,runs[r['rank']-1][:3],cpu()-start,flush=True)
if __name__=='__main__': run()
