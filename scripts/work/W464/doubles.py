"""Envelope for optional contraction of consecutive identical letters."""
from collections import Counter
import itertools, json, random, time
from screen import OUT, BOOKS, readbook
from replay import constraints, independent, physical, pairs
from distance import direct

def raw_paths(s,n,local):
    # At any duplicate after the first character, either consume or skip.
    at={b:a for a,b in local}
    def extend(i,j,t):
        while j<len(s):
            if j>i and s[j]==s[j-1]:
                yield from extend(i,j+1,t)
            if len(t) in at and t[at[len(t)]]!=s[j]: return
            t+=s[j]
            j+=1
            if len(t)==n:
                yield i,j,t
                return
    for i in range(len(s)-n+1):
        yield from extend(i,i,'')

def by_run(s,n,local):
    chunks=[]
    start=0
    for c,group in itertools.groupby(s):
        size=len(list(group))
        chunks.append((c,size,start))
        start+=size
    tests=[[] for _ in range(n)]
    for a,b in local: tests[b].append(a)
    def visit(k,t,skip):
        while k<len(chunks):
            c,size,j=chunks[k]
            stop=min(size-skip,n-len(t))
            for d in range(1,stop+1):
                if tests[len(t)] and any(t[a]!=c for a in tests[len(t)]): return
                t+=c
                if len(t)==n:
                    # A final run of d retained letters can end at any of its
                    # positions d..size if at least its first atom was retained.
                    if d==1: yield j+skip+1,t
                    else:
                        for off in range(d+skip,size+1): yield j+off,t
                    return
                if d<stop: yield from visit(k+1,t,0)
            k+=1
            skip=0
    for k,(c,size,j) in enumerate(chunks):
        for skip in range(size):
            for end,t in visit(k,'',skip):
                yield j+skip,end,t

def tests():
    rng=random.Random(464409)
    for _ in range(350):
        s=''.join(rng.choices('aabc',k=rng.randrange(5,14)))
        n=rng.randrange(3,6)
        P=list(zip(range(n//2),range((n+1)//2,n)))
        expected=set()
        for seq in itertools.combinations(range(len(s)),n):
            if any(len(set(s[i:j]))>1 for i,j in zip(seq,seq[1:])): continue
            t=''.join(s[a] for a in seq)
            if all(t[a]==t[b] for a,b in P): expected.add((seq[0],seq[-1]+1,t))
        assert set(raw_paths(s,n,P))==expected
        assert set(by_run(s,n,P))==expected

def consistent(s,x):
    orig=[(c,len(list(group))) for c,group in itertools.groupby(s)]
    out=[(c,len(list(group))) for c,group in itertools.groupby(x)]
    assert len(orig)==len(out)
    collapse=set()
    keep=set()
    for (a,n),(b,m) in zip(orig,out):
        assert a==b and 1<=m<=n
        if n>1:
            if m==n: keep.add(a)
            elif m==1: collapse.add(a)
            else: return False
    return not keep.intersection(collapse)

def run():
    t=time.monotonic()
    tests()
    e=constraints()[0]
    v=physical()
    P=[(i,j) for i,j in pairs(e) if not i<28<=j]
    menus=[row['bridges'] for row in json.loads((OUT/'bridges.json').read_text())['menu']]
    hits=[]
    result={}
    for lang in BOOKS:
        arms=0
        starts=[0]*len(menus)
        for ri,((s,_,_),(s2,_,_)) in enumerate(zip(readbook(lang),independent(lang)),1):
            rows=set(raw_paths(s,46,P))
            assert rows==set(by_run(s2,46,P))
            arms+=len(rows)
            for k,edges in enumerate(menus):
                ok=set()
                for i,j,x in sorted(rows):
                    if all(x[a]==x[b] for a,b in edges):
                        ok.add(i)
                        if not k:
                            direct(x,v)
                            hits.append([lang,ri,i,j,x,consistent(s[i:j],x)])
                starts[k]+=len(ok)
            if ri%10==0: print(lang,ri,arms,starts[0],time.monotonic()-t,flush=True)
        result[lang]=dict(both=arms,starts=starts)
    pool=[sum(r['starts'][i] for r in result.values()) for i in range(len(menus))]
    print(pool)
    (OUT/'doubles.json').write_text(json.dumps(dict(results=result,hits=hits,
        inclusive=sum(n>=pool[0] for n in pool),seconds=time.monotonic()-t),ensure_ascii=False)+'\n')
if __name__=='__main__': run()
