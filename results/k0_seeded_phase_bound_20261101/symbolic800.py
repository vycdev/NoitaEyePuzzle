"""Sound interval circuit and phase trees. No literal observer import."""
from math import gcd
OPS={'nodes':0,'abstract_words':0}
def frame_ok(f):
    n=len(f['S']);U=set(range(n));F=f['WF'];N=f['WN'];R=f['read']
    if set(f['S'])!=U or len(set(f['S']))!=n or len(set(R))!=len(R) or not set(R)<=U:raise ValueError('INVALID_FRAME')
    if min(len(F),len(N))<2 or len(set(F+N))!=len(F+N) or not set(F+N)<=U:raise ValueError('INVALID_POOLS')
def geometry(w,c):
    B=1<<w;d=(24*c)%B;g=gcd(d,B);L=B//g
    return B,d,g,L,(d//g)%L
def hull_mod(a,b,B):
    return (a%B,b%B) if a//B==b//B else (0,B-1)
def add(a,b,B):return hull_mod(a[0]+b[0],a[1]+b[1],B)
def mul(a,b,B):return hull_mod(a[0]*b[0],a[1]*b[1],B)
def bits(a):
    free=(1<<(a[0]^a[1]).bit_length())-1
    return a[0]&~free,free
def bxor(a,b):
    x,u=bits(a);y,v=bits(b);free=u|v;lo=(x^y)&~free
    return lo,lo|free
def bor(a,k):
    x,u=bits(a);return x|k,(x|u)|k
def shr(a,k):return a[0]>>k,a[1]>>k
def abstract_word(s,w,native):
    OPS['abstract_words']+=1;B=1<<w;c=0x6D2B79F5 if native else 5
    s=add(s,(c,c),B);p=15 if native else max(1,w//2);q=7 if native else max(1,w//3)
    t=mul(bxor(s,shr(s,p)),bor(s,1),B)
    z=bxor(add(t,mul(bxor(t,shr(t,q)),bor(t,61 if native else 3),B),B),t)
    return s,bxor(z,shr(z,14 if native else p))
def phase_hull(r,lo,hi,w,c):
    B,d,g,L,k=geometry(w,c)
    q=hull_mod(k*lo,k*(hi-1),L)
    return r+g*q[0],r+g*q[1]
def classify(r,lo,hi,w,f,native=False):
    frame_ok(f);B=1<<w;c=0x6D2B79F5 if native else 5
    s=phase_hull(r,lo,hi,w,c);W=f['WF']+f['WN'];R=set(f['read'])
    inv={v:i for i,v in enumerate(f['S'])};locations=[{inv[t]} for t in f['read']]
    for _ in range(8):
        s,u=abstract_word(s,w,native);xs=W[(u[0]*len(W))//B:(u[1]*len(W))//B+1]
        s,u=abstract_word(s,w,native)
        if native:crosses=([True] if u[1]<67316681 else [False] if u[0]>=67316681 else [False,True])
        else:crosses=([True] if (u[1]*100)//B<20 else [False] if (u[0]*100)//B>=20 else [False,True])
        s,v=abstract_word(s,w,native);pairs=set()
        for x in xs:
            same=f['WF'] if x in f['WF'] else f['WN'];other=f['WN'] if x in f['WF'] else f['WF']
            for cross in crosses:
                ys=[y for y in (other if cross else same) if y!=x]
                for y in ys[(v[0]*len(ys))//B:(v[1]*len(ys))//B+1]:pairs.add((x,y))
        assert pairs
        locations=[{(y if z==x else x if z==y else z) for z in loc for x,y in pairs} for loc in locations]
    return ['R' if loc<=R else 'A' if not loc&R else '?' for loc in locations]
def tree(w,f,maxdepth=None,native=False):
    frame_ok(f);c=0x6D2B79F5 if native else 5;B,d,g,L,k=geometry(w,c)
    if maxdepth is None:maxdepth=L.bit_length()-1
    def visit(r,lo,hi,depth):
        OPS['nodes']+=1;labels=classify(r,lo,hi,w,f,native)
        v=dict(lo=lo,hi=hi,labels=labels)
        if '?' in labels and hi-lo>1 and depth<maxdepth:
            mid=(lo+hi)//2;v['children']=[visit(r,lo,mid,depth+1),visit(r,mid,hi,depth+1)]
        return v
    return dict(schema='phase800-v1',w=w,c=c,B=B,stride=d,classes=g,L=L,phase_multiplier=k,
                frame=f,roots=[visit(r,0,L,0) for r in range(g)],native=native,
                claim='seeded_internal_state',prior='uniform_internal_state')
def leaves(node):
    if 'children' in node:
        for v in node['children']:yield from leaves(v)
    else:yield node
