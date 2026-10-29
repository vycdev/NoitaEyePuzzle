#!/Users/vycdev/eyeloop/venv/bin/python
"""Independent step 310 components; pilot only, no production census."""
from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import comb

OPEN=(24,24,24,5,9,5,20,20,20)

def sufficient(S):
    rows=[Counter(s[o:]) for s,o in zip(S,OPEN)]
    ns=[sum(c.values()) for c in rows]; n=sum(ns); allc=sum(rows,Counter())
    b=Fraction(83*sum(x*x for x in allc.values())-n*n,n)
    cross=sum(rows[i][a]*rows[j][a] for i in range(9) for j in range(i+1,9) for a in range(83))
    c6=Fraction(166*cross, n)-Fraction(2*sum(ns[i]*ns[j] for i in range(9) for j in range(i+1,9)),n)
    lags=[0]*32; opp=[0]*32
    for i,j in combinations(range(9),2):
        a,z=S[i],S[j]; end=min(len(a),len(z)); d=0
        while d<end and a[d]==z[d]: d+=1
        if d==0 or d==end: continue
        for k in range(1,min(32,end-d-1)+1):
            opp[k-1]+=1; lags[k-1]+=a[d+k]==z[d+k]
    s=sum(lags); early=sum(lags[:8])
    return dict(b=b,C6=c6,S2=s,early=early,lags=lags,opportunities=opp,n=n,counts=[dict(x) for x in rows])

def direct(S):
    seq=[v for s,o in zip(S,OPEN) for v in s[o:]]; n=len(seq)
    b=Fraction(83*sum(x==y for x in seq for y in seq)-n*n,n)
    tails=[s[o:] for s,o in zip(S,OPEN)]
    c6=Fraction(2*sum(83*sum(x==y for x in tails[i] for y in tails[j])-len(tails[i])*len(tails[j]) for i,j in combinations(range(9),2)),n)
    return b,c6

def onset(x):
    return x['b']>=Fraction(110904,1000) and x['C6']>=Fraction(325091324,10000000) and 0<x['S2']<=66 and 1000*x['early']<=227*x['S2']

def physical(q):
    k=q['key']; deck=k['deck']; read=k['read']; acts=k['actions']; n=len(deck)
    assert sorted(deck)==list(range(83)) and len(set(read))==len(read) and all(0<=p<n for p in read)
    assert len(acts)==len(read) and all(sorted(u)==list(range(83)) for u in acts)
    total=0
    for plain,cipher in zip(q['pt'],q['S']):
        assert len(plain)==len(cipher)
        state=deck[:]; previous=None
        for a,c in zip(plain,cipher):
            assert 0<=a<len(read)
            if previous is not None: assert state.index(previous) not in read
            assert state[read[a]]==c and read.index(state.index(c))==a
            inv=[0]*n
            for dest,src in enumerate(acts[a]): inv[src]=dest
            nxt=[None]*n
            for src,label in enumerate(state): nxt[inv[src]]=label
            state=nxt; previous=c; total+=1
    return total

def subset_distribution(values,k):
    dp=[Counter() for _ in range(k+1)]; dp[0][0]=1
    for v in values:
        for j in range(k,0,-1):
            for s,count in list(dp[j-1].items()): dp[j][s+v]+=count
    return dp[k]

def tiny_controls():
    for n in range(1,9):
        for k in range(n+1):
            for values in ([i%2 for i in range(n)],[i//2 for i in range(n)],[0]*n):
                expected=Counter(sum(values[i] for i in c) for c in combinations(range(n),k))
                assert subset_distribution(values,k)==expected
                assert sum(expected.values())==comb(n,k)
                other=subset_distribution(values,n-k)
                assert all(expected[s]==other[sum(values)-s] for s in expected)
    # Equality boundaries, zero onset and 15/66 sensitivity are distinct.
    x=dict(b=Fraction(110904,1000),C6=Fraction(325091324,10000000),S2=1000,early=227)
    assert not onset(x)
    x['S2']=0; x['early']=0; assert not onset(x)
    x['S2']=  1; x['early']=0; assert onset(x)
    x['b']-=Fraction(1,100000); assert not onset(x)
    return 'PASS'

if __name__=='__main__':
    print(tiny_controls())

AE={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def scan(S):
    cuts=[]
    for i,a in enumerate(S):
        prefix=[]
        for b in S[:i]:
            d=0
            while d<min(len(a),len(b)) and a[d]==b[d]:d+=1
            prefix.append(d)
        cuts.append(max(prefix,default=0))
    out=[]
    for i,j in combinations(range(len(S)),2):
        a,b=S[i],S[j]
        for off in range(1-len(a),len(b)):
            lo=max(cuts[i],cuts[j]-off,0,-off); hi=min(len(a),len(b)-off)
            if hi-lo<24:continue
            forward={}; reverse={}; counts=Counter(); e=lo; last=-1; equal=0
            for s in range(lo,hi):
                while e<hi:
                    x,y=a[e],b[e+off]
                    if (x in forward and forward[x]!=y) or (y in reverse and reverse[y]!=x):break
                    forward[x]=y; reverse[y]=x; counts[x]+=1; equal+=x==y; e+=1
                length=e-s
                if e>last:
                    if length>=24 and 4*equal<=length and length-len(forward)>=3:
                        out.append(dict(i=i,j=j,start=s,end=e,other_start=s+off,other_end=e+off,offset=off,length=length,strength=length-len(forward),distinct=len(forward),literal_equalities=equal,arrows=sorted(forward.items())))
                    last=e
                x,y=a[s],b[s+off]; counts[x]-=1; equal-=x==y
                if counts[x]==0: del forward[x]; del reverse[y]
    return out

def is_ae(h):return (h['i'],h['j'],h['start'],h['other_start'],h['length']) in AE

def structure(S,H,seconds=10):
    import time
    from collections import defaultdict
    edges=[]; adjacency=defaultdict(list); offsets=defaultdict(set)
    for idx,h in enumerate(H):
        i,j=h['i'],h['j']; d=h['offset']; m=dict(h['arrows'])
        assert len(m)==len(set(m.values())) and all(m[S[i][t]]==S[j][t+d] for t in range(h['start'],h['end']))
        edges.extend([(i,j,h['start'],h['end'],d,m,2*idx),(j,i,h['other_start'],h['other_end'],-d,{v:k for k,v in m.items()},2*idx+1)])
        offsets[i,j].add(d)
    for e in edges: adjacency[e[0]].append(e)
    nc=0
    for i in range(len(H)):
        f=dict(H[i]['arrows'])
        for j in range(i):
            if is_ae(H[i]) and is_ae(H[j]):continue
            g=dict(H[j]['arrows'])
            for x in f.keys() & g.keys():
                if f[x] in g and g[x] in f and g[f[x]]!=f[g[x]]: nc+=1
    best=bad=0; tri=None
    for e in edges:
        a,b,lo,hi,d,f,c=e
        for z in adjacency[b]:
            if z[1]==a:continue
            for w in adjacency[z[1]]:
                if w[1]!=a or d+z[4]+w[4]!=0:continue
                l=max(lo,z[2]-d,w[2]-d-z[4]); r=min(hi,z[3]-d,w[3]-d-z[4])
                if l>=r:continue
                labels=set(S[a][l:r]); failed=sum(w[5][z[5][f[x]]]!=x for x in labels); bad+=failed
                if not failed and len(labels)>best:best=len(labels); tri=[c,z[6],w[6],l,r]
    started=time.monotonic(); cert=[]; capped=False
    def dfs(root,at,seen,offset,lo,hi,path):
        nonlocal capped
        if time.monotonic()-started>=seconds: capped=True; return
        for e in adjacency[at]:
            if e[6]==(path[-1]^1):continue
            l=max(lo,e[2]-offset);r=min(hi,e[3]-offset)
            if l>=r:continue
            newoff=offset+e[4]; depth=len(path)+1
            if e[1]==root:
                if depth<=8 and newoff==0 and path[0]<(e[6]^1):cert.append([*path,e[6]])
            elif depth<8 and e[1]>root and e[1] not in seen:
                dfs(root,e[1],seen|{e[1]},newoff,l,r,path+[e[6]])
            if capped or len(cert)>=69:return
    for root in range(len(S)):
        for e in adjacency[root]:
            if e[1]>root:dfs(root,e[1],{root,e[1]},e[4],e[2],e[3],[e[6]])
            if capped or len(cert)>=69:break
        if capped or len(cert)>=69:break
    return dict(passages=len(H),extras=sum(not is_ae(h) for h in H),max_offsets=max(map(len,offsets.values()),default=0),closures=len(cert),closure_status='UNKNOWN' if capped else 'AT_LEAST' if len(cert)>=69 else 'EXACT',closure_certificates=cert,noncommuting=nc,triangle_agreements=best,triangle_failures=bad,triangle_certificate=tri)
