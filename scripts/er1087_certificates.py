"""Independent literal block-law and parent-exclusion certificate checker."""
from er1087_models import *
def pattern(seq):
    names={}
    return tuple(names.setdefault(v,len(names)) for v in seq)
def lcp(a,b):return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
def fork(i,j):return 24 if j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in [4,6,7,8] and j in [4,6,7,8] else 5
def prefixes():return [max(fork(*sorted([i,j])) for j in range(9) if j!=i)+1 for i in range(9)]
def detected(ct):
    # Enumerate every start pair directly, grow its bijection maximally, and
    # reject any left-extendible interval. This does not call either detector.
    cut=[max([lcp(ct[a],ct[b]) for a in range(b)]+[0]) for b in range(9)]
    hits=[]
    for i,j in itertools.combinations(range(9),2):
        x,y=ct[i],ct[j]
        for s in range(cut[i],len(x)-23):
            for u in range(cut[j],len(y)-23):
                f={};g={};n=0;literal=0
                for a,b in zip(x[s:],y[u:]):
                    if (a in f and f[a]!=b) or (b in g and g[b]!=a):break
                    f[a]=b;g[b]=a;n+=1;literal+=a==b
                if n<24 or n-len(f)<3 or literal*4>n:continue
                if s>cut[i] and u>cut[j]:
                    a,b=x[s-1],y[u-1]
                    if (a not in f or f[a]==b) and (b not in g or g[b]==a):continue
                hits.append(dict(i=i,j=j,s=s,t=s+n,u=u,v=u+n,n=n))
    return sorted(hits,key=lambda h:(h['i'],h['j'],h['u']-h['s'],h['s']))
def conflicts(T,truth,child):
    result=[]
    for q in range(len(T)):
        forward={};inverse={};bad=None
        for b,(row,cy) in enumerate(zip(truth,child)):
            physical=q
            for t,(a,glyph) in enumerate(zip(row,cy)):
                physical=T[physical][a]
                base=dict(q=q,body=b,offset=t,physical=physical,glyph=glyph)
                if physical in forward and forward[physical]!=glyph:
                    bad=dict(**base,kind='function',conflicting_glyph=forward[physical]);break
                if glyph in inverse and inverse[glyph]!=physical:
                    bad=dict(**base,kind='injectivity',conflicting_state=inverse[glyph]);break
                forward[physical]=glyph;inverse[glyph]=physical
            if bad:break
        if bad is None:return None
        result.append(bad)
    return result
def check(parent,child,cert,T=None,truth=None):
    assert list(map(len,parent))==list(map(len,child))
    assert all(collections.Counter(a)==collections.Counter(b) for a,b in zip(parent,child))
    assert all(lcp(child[i],child[j])==fork(i,j) for i,j in itertools.combinations(range(9),2))
    assert not any(a==b for r in child for a,b in zip(r,r[1:]))
    assert pattern(sum(parent,[]))!=pattern(sum(child,[]))
    strict='fixed_positions' in cert
    if strict:
        hits=detected(parent)
        assert hits==cert['detected_blocks'],('detected blocks differ',len(hits),len(cert['detected_blocks']))
        fixed=[set(range(k)) for k in prefixes()]
        for i in [0,1]:fixed[i].update(range(49))
        for h in hits:
            for b,s in [(h['i'],h['s']),(h['j'],h['u'])]:fixed[b].update(range(max(0,s-1),min(len(parent[b]),s+h['n']+1)))
        assert [sorted(v) for v in fixed]==cert['fixed_positions']
        assert all(parent[b][t]==child[b][t] for b in range(9) for t in fixed[b])
        assert [a==b for a,b in zip(child[0][:49],child[1][:49])]==[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
        assert sum(a!=b for a,b in zip(sum(parent,[]),sum(child,[])))>=30
        runs=[]
        for b,r in enumerate(parent):
            start=0
            while start<len(r):
                if start in fixed[b]:start+=1;continue
                end=start+1
                while end<len(r) and end not in fixed[b]:end+=1
                if end-start>=5:runs.append([b,start,end])
                start=end
        assert runs==cert['runs']
        attempt=cert['attempt']
    else:
        fixed=prefixes();assert fixed==cert['fixed_prefix_lengths']
        assert all(a[:k]==b[:k] for a,b,k in zip(parent,child,fixed))
        runs=[[b,k,len(r)] for b,(k,r) in enumerate(zip(fixed,parent))]
        def windows(ct):return {(b,s):pattern(r[s:s+34]) for b,(k,r) in enumerate(zip(fixed,ct)) for s in range(k,len(r)-33)}
        before,after=windows(parent),windows(child);assert before!=after
        pairs=[(p,q) for p,q in itertools.combinations(before,2) if p[1]!=q[1] and before[p]==before[q]]
        broken=sum(after[p]!=after[q] for p,q in pairs)
        assert len(pairs)==cert['parent_shifted_pairs'] and broken==cert['broken_parent_shifted_pairs']
        assert not pairs or broken>0
        attempt=cert['accepted_attempt']
    # Recount the actual block transport under the recorded RNG, not its flags.
    rng=random.Random(cert['seed'])
    for _ in range(attempt+1):
        proposed=[r[:] for r in parent]
        for b,s,e in runs:
            blocks=[parent[b][t:min(t+4,e)] for t in range(s,e,4)];rng.shuffle(blocks);proposed[b][s:e]=sum(blocks,[])
    assert proposed==child,'block RNG replay differs'
    count=0
    if truth is not None:
        expected=conflicts(T,truth,child)
        assert expected is not None and expected==cert['parent_plaintext_exclusion']
        count=len(expected)
    edge=cert.get('whole_unknown_family_exclusion')
    if edge is not None:
        assert truth is not None
        sources=[]
        for key in ['first','second']:
            w=edge[key];b,t=w['body'],w['offset']
            assert t>0 and child[b][t-1:t+1]==edge['edge']
            assert truth[b][t]==w['source_rank'];sources.append(w['source_rank'])
        assert sources[0]!=sources[1]
    return dict(block_law=True,reset_conflicts=count,two_edge=edge is not None,strict=strict,detected_blocks=len(hits) if strict else None)
