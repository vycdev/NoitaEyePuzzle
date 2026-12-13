"""Align all within-word monomer/dimer parses by previous-occurrence distance."""
from collections import Counter, defaultdict
from functools import lru_cache
import time, itertools, json, math
import link as c


def choices(words):
    s=''.join(words)
    ends=set(itertools.accumulate(map(len,words)))
    return [[s[i:i+1]]+([s[i:i+2]] if i+1 not in ends else []) for i in range(len(s))]


def sizes(opts):
    @lru_cache(None)
    def visit(i):
        if i==len(opts): return Counter({0:1})
        r=Counter()
        for v in opts[i]:
            for n,k in visit(i+len(v)).items(): r[n+1]+=k
        return r
    return visit(0)


def solve(words,rows,initial=None):
    opts=choices(words)
    # Bits denote starts, with no overflow into the next panel.
    mask=[defaultdict(int) for _ in opts]
    where=[]
    for p,row in enumerate(rows):
        for j in range(len(row)):
            prev={}
            for n,y in enumerate(row[j:j+len(opts)]):
                mask[n][n-prev.get(y,n)] |= 1<<len(where)
                prev[y]=n
            where.append((p,j))
    survivors=[]; seen=Counter()
    pos={}; path=[]
    def visit(i,bits,last=None,flag=0):
        n=len(path)
        seen[n]+=1
        if i==len(opts):
            while bits:
                bit=bits&-bits
                p,j=where[bit.bit_length()-1]
                survivors.append((p,j,tuple(path),tuple(rows[p][j:j+n])))
                bits^=bit
            return
        for v in opts[i]:
            h=1-flag if v==last else 0
            key=v,h
            k=pos.get(key,n)
            live=bits&mask[n][n-k]
            if live:
                pos[key]=n
                path.append(key)
                visit(i+len(v),live,v,h)
                path.pop()
                if k==n: del pos[key]
                else: pos[key]=k
    visit(0,(1<<len(where))-1,initial)
    return sizes(opts),survivors,seen


def free(t,words,lock):
    a=sum(map(len,words[:lock]))
    b=a+len(words[lock])
    return [not a<=n<b for n in itertools.accumulate([0]+[len(v) for v,_ in t[:-1]])]


def join(a,b,words):
    stats=Counter(); first={}
    for p,j,s,x in a:
        f=free(s,words[0],4)
        for q,k,t,y in b:
            if p==q: continue
            stats['pairs']+=1
            ok=c.base.code(s+t)==c.base.code(x+y)
            if ok:
                assert c.base.conflict(s+t,x+y)[0]==len(x+y)
                g=free(t,words[1],0)
                hit=len(c.transfers((s,f),(t,g))['outside'])>=4
                lock=bool({v for v,z in zip(s,f) if not z}&{v for v,z in zip(t,g) if not z})
                for name,keep in [('joint',True),('linked',hit),('lock',hit and lock)]:
                    if keep:
                        stats[name]+=1
                        first.setdefault(name,[p,j,s,q,k,t])
    return stats,first


def plant(words,i):
    r=c.rng('tile',i)
    labels=list(range(83)); r.shuffle(labels)
    mapping={}
    planted=[]; rows=[]
    for p,v in enumerate(words):
        opts=choices(v)
        seq=[]; j=0
        while j<len(opts):
            tok=r.choice(opts[j])
            seq.append(tok)
            j+=len(tok)
        path=tuple((tok,k%2) for tok,run in itertools.groupby(seq) for k,_ in enumerate(run))
        y=tuple(mapping.setdefault(t,labels[len(mapping)]) for t in path)
        rows.append(y); planted.append((p,0,path,y))
    for v,goal in zip(words,planted): assert goal in solve(v,rows)[1]
    assert c.base.code(planted[0][2]+planted[1][2])==c.base.code(rows[0]+rows[1])


def brute():
    def allpaths(s):
        if not s:
            yield []
        for i in range(1,min(2,len(s))+1):
            for tail in allpaths(s[i:]): yield [s[:i]]+tail
    rows=list(itertools.product(range(3),repeat=5))
    for w in itertools.product('AB',repeat=5):
        words=[''.join(w[:2]),''.join(w[2:])]
        expected=set()
        for u,v in itertools.product(*(allpaths(z) for z in words)):
            path=tuple((t,i%2) for t,g in itertools.groupby(u+v) for i,_ in enumerate(g))
            for p,row in enumerate(rows):
                for j in range(6-len(path)):
                    y=row[j:j+len(path)]
                    if c.base.code(path)==c.base.code(y): expected.add((p,j,path,y))
        got=solve(words,rows)[1]
        assert len(got)==len(expected) and set(got)==expected


def main():
    start=time.monotonic()
    words=c.source()
    brute()
    for i in range(1,25): plant(words,i)
    rows=c.base.eyes()
    ans=[]; survivors=[]
    for v in words:
        freq,live,seen=solve(v,rows)
        stats=dict(parses=sum(freq.values()),lengths=freq,live_prefixes=seen,
                   valid=len(live),by_length=Counter(len(s) for p,j,s,x in live),
                   distinct_starts=len({(p,j) for p,j,s,x in live}),first=live[:1],
                   placements=[sum((len(row)+1-k)*n for k,n in freq.items()) for row in rows])
        print(stats,flush=True)
        ans.append(stats); survivors.append(live)
    menu=sum(n*m for p,n in enumerate(ans[0]['placements']) for q,m in enumerate(ans[1]['placements']) if p!=q)
    joint=join(*survivors,words)
    data=dict(local=ans,menu=menu,joint=joint,seconds=time.monotonic()-start)
    print(menu,joint,data['seconds'])
    (c.OUT/'tile.json').write_text(json.dumps(data,indent=1)+'\n')


if __name__=='__main__': main()
