"""Deterministic supplied geometry; no source draws or natural text."""
from copy import deepcopy

def construct(bases,books=(),plan=(),unknown=()):
    chars=[list(x) for x in bases]
    tags=[[dict(kind='residual',value=c) for c in x] for x in bases]
    for serial,(i,p,b,q,n,d) in enumerate(plan):
        for t in range(max(0,p),min(len(chars[i]),p+n)):
            u=t-p;chars[i][t]=books[b][q+u]
            tags[i][t]=dict(kind='donor',donor=d,book=b,at=q+u,column=u,write=serial)
    for i,p in unknown:tags[i][p]=None
    return dict(bases=list(bases),books=list(books),plan=[list(x) for x in plan],
                bodies=[''.join(x) for x in chars],provenance=tags)

def scaling(k,s,independent=False):
    T=24+s
    W='ABA '*6 if T==24 else 'ABA '*3+'ABAB '*3
    assert len(W)==T
    U=W+'C ';bases=['D'+U*k,'EF'+U*k]
    plan=[]
    for r in range(k):
        plan.extend([[0,1+r*len(U),0,0,T,str(r)],[1,2+r*len(U),0,0,T,str(r)]])
    if not independent:return construct(bases,[W+'D'],plan)
    # Reverse-position constructor, independent of the primary forward writer.
    tags=[];bodies=[]
    for i,base in enumerate(bases):
        row=[];out=[]
        for p,c in enumerate(base):
            token=dict(kind='residual',value=c)
            for serial in reversed(range(len(plan))):
                a,start,b,q,n,d=plan[serial]
                if a==i and start<=p<start+n:
                    c=(W+'D')[q+p-start]
                    token=dict(kind='donor',donor=d,book=b,at=q+p-start,column=p-start,write=serial)
                    break
            row.append(token);out.append(c)
        tags.append(row);bodies.append(''.join(out))
    return dict(bases=bases,books=[W+'D'],plan=plan,bodies=bodies,provenance=tags)

def fixtures():
    yield 'omitted_residual',construct(['XABCYDEFG','ZZABCWDEFG'],['ABC'],
        [(0,1,0,0,3,'a'),(1,2,0,0,3,'a')]),3,0
    yield 'trimmed_short',construct(['QABCDEZ','RRABCDEY'],['A'],
        [(0,1,0,0,1,'a'),(1,2,0,0,1,'a')]),2,3
    yield 'clipped_context',construct(['XYABCDE','ZZXYABCDE'],['ABCDEZ'],
        [(0,2,0,0,6,'a'),(1,4,0,0,6,'a')]),6,1
    yield 'negative_clip',construct(['QQQQ','RRRRR'],['ABCDE'],
        [(0,-1,0,0,5,'a'),(1,0,0,0,5,'a')]),3,0
    yield 'repeated_coordinates',scaling(2,0),24,0
    p=[(0,1,0,0,7,'a'),(1,2,0,0,7,'a')]
    yield 'matching_overwrite',construct(['XABCDEFGY','ZZABCDEFGW'],['ABCDEFG'],
        p+[(0,4,0,3,1,'b')]),3,0
    yield 'unequal_overwrite',construct(['XABCDEFGY','ZZABCDEFGW'],['ABCDEFG','Q'],
        p+[(0,4,1,0,1,'b')]),3,0
    yield 'unknown_provenance',construct(['XABCY','ZZABCW'],unknown=[(0,2)]),3,0
    yield 'zero_offset',construct(['ABC','ABC']),3,0
    # Two adjacent donor islands yield touching forced intervals, while the
    # complete literal maximal interval remains a single run.
    yield 'touching_forced',construct(['XABCDEFY','ZZABCDEFW'],['ABCDEF'],
        [(0,1,0,0,3,'a'),(1,2,0,0,3,'a'),(0,4,0,3,3,'b'),(1,5,0,3,3,'b')]),3,0
    yield 'weighted_isolates',construct(['XABCY','ZZABCW','QQ'],['ABC'],
        [(0,1,0,0,3,'a'),(1,2,0,0,3,'a')]),3,0
    yield 'threshold_short',construct(['XABCY','ZZABCW']),3,1
    yield 'threshold_exact',construct(['XABCDY','ZZABCDW']),3,1
    yield 'empty_bodies',construct(['','ABC','']),1,0
