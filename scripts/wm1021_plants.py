"""969-style equality projection with complete observed-mask conditioning.

All literal source letters come from public book windows. The prefix/copy seams
and supplied-key-conditioned mask are disclosed; these are synthetic puzzle
packets, not continuous natural passages. No solver reads these answer files.
"""
from wm1021_common import *
from wm1021_designs import transform,invert
from wm1021_models import pull,readers,encode
from wm1021_physical import encrypt,decode
def layout():
    pairs=PAIRS;parent=list(range(1027))
    def root(x):
        while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
        return x
    def join(x,y):parent[root(y)]=root(x)
    for b,c,n in TREE:
        for t in range(n):join(OFF[b]+t,OFF[c]+t)
    for b,s,c,t,n in pairs:
        for u in range(n):join(OFF[b]+s+u,OFF[c]+t+u)
    ids=[root(x)for x in range(1027)]
    edges={tuple(sorted((ids[OFF[b]+t],ids[OFF[c]+t])))for b,c,t in TREE}
    assert all(a!=b for a,b in edges),'Copied-source premise contradicts opening forks'
    return pairs,ids,edges
def draw_q(rng,proposal):
    q=list(range(83));rng.shuffle(q)
    if proposal=='ANCHOR8':
        for y in range(8):z=q.index(y);q[y],q[z]=q[z],q[y]
    elif proposal=='ORDER12':q[:12]=sorted(q[:12])
    elif proposal=='AFFINE6':
        a=rng.randrange(1,83);b=rng.randrange(83)
        for y in range(6):p=(a*y+b)%83;z=q.index(p);q[y],q[z]=q[z],q[y]
    return q
def make(source,A,seed,proposal='BASE',forced_prefixes=None,spec=None):
    pairs,ids,edges=layout();rng=random.Random(seed);keyrng=random.Random(seed+10000)
    w=[keyrng.randrange(A),keyrng.randrange(A),0,0];q=draw_q(keyrng,proposal)
    P=[pull('M61_A4',tuple(w),a,A)for a in range(A)];rs=readers(A)
    windows=[rng.randrange(len(source)-n)for n in L];base=[[ABC[A].index(c)for c in source[s:s+n]]for s,n in zip(windows,L)]
    original_base=[r[:]for r in base]
    if spec:base=[transform(r,spec)for r in base]
    neighbours=collections.defaultdict(set)
    for x,y in edges:neighbours[x].add(y);neighbours[y].add(x)
    values={};maskroots={ids[OFF[b]+t]for b in [0,1]for t in range(49)}
    mask=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
    def allowed(x,a):return all(values.get(z)!=a for z in neighbours[x])
    if forced_prefixes is not None:
        for b,row in enumerate(forced_prefixes):
            for t,a in enumerate(row):
                if a<0:continue
                x=ids[OFF[b]+t];assert x not in values or values[x]==a
                assert allowed(x,a);values[x]=a
    for b,row in enumerate(base):
        for t,a in enumerate(row):
            x=ids[OFF[b]+t]
            if x in values or x in maskroots:continue
            off=windows[b]+t
            while not allowed(x,a):off+=1;a=ABC[A].index(source[off%len(source)])
            values[x]=a
    available=sorted({ABC[A].index(c)for c in source});preferred=[]
    for t in range(49):
        letters=available[:];rng.shuffle(letters)
        a=base[0][t]
        if a in letters:letters.remove(a);letters.insert(0,a)
        preferred.append(letters)
    pt=[[],[]];visits=0;max_t=0;began=time.monotonic();limit=90
    def grow(t,d0,d1):
        nonlocal visits,max_t
        visits+=1;max_t=max(max_t,t)
        if visits%1024==0 and time.monotonic()-began>limit:return False
        if t==49:return True
        x,y=ids[t],ids[OFF[1]+t]
        ax=[values[x]]if x in values else preferred[t]
        by=[values[y]]if y in values else preferred[t][t%len(preferred[t]):]+preferred[t][:t%len(preferred[t])]
        if t<24:choices=[(a,a)for a in ax if a in by]
        elif mask[t]:
            lookup={d1[rs[b]]:b for b in by};choices=[(a,lookup[d0[rs[a]]])for a in ax if d0[rs[a]]in lookup]
        else:choices=[(a,b)for a in ax for b in by if d0[rs[a]]!=d1[rs[b]]]
        for a,b in choices:
            if (x==y and a!=b)or not allowed(x,a)or not allowed(y,b)or(y in neighbours[x]and a==b):continue
            new=[]
            if x not in values:values[x]=a;new.append(x)
            if y not in values:values[y]=b;new.append(y)
            pt[0].append(a);pt[1].append(b)
            if grow(t+1,[d0[p]for p in P[a]],[d1[p]for p in P[b]]):return True
            pt[0].pop();pt[1].pop()
            for z in new:del values[z]
            if time.monotonic()-began>limit:return False
        return False
    good=grow(0,list(range(83)),list(range(83)))
    assert good,('MASK_SOURCE_CONSTRUCTION_LIMIT',seed,w,visits,max_t,time.monotonic()-began)
    # All mask roots are assigned; fill any remaining root from literal windows.
    for b,row in enumerate(base):
        for t,a in enumerate(row):
            x=ids[OFF[b]+t]
            if x in values:continue
            off=windows[b]+t
            while not allowed(x,a):off+=1;a=ABC[A].index(source[off%len(source)])
            values[x]=a
    text=[[values[ids[OFF[b]+t]]for t in range(L[b])]for b in range(9)]
    validate_framing(text);assert all(text[b][s:s+n]==text[c][t:t+n]for b,s,c,t,n in pairs)
    ct=encrypt('M61_A4',w,q,text,A);assert ct==encode('M61_A4',w,q,text,A)and decode('M61_A4',w,q,ct,A)==text
    validate_framing(ct);assert [a==b for a,b in zip(ct[0][:49],ct[1][:49])]==mask
    assert all(a!=b for row in ct for a,b in zip(row,row[1:]))
    assert all(pattern(ct[b][s:s+n])==pattern(ct[c][t:t+n])for b,s,c,t,n in pairs)
    ans=dict(A=A,w=w,q=q,text=text,seed=seed,proposal=proposal,source_sha256=hashlib.sha256(source.encode()).hexdigest(),windows=windows,mask_conditioning_visits=visits,mask_conditioning_seconds=time.monotonic()-began,pairs=pairs,all18_observed_copy_coordinates=True,full49_mask=True,distinct_labels=len(set(flatten(ct))))
    ans.update(original=[invert(row,spec)for row in text]if spec else text,original_base=original_base,spec=spec,original_chars_preserved=sum(a==b for x,y in zip(original_base,[invert(row,spec)for row in text]if spec else text)for a,b in zip(x,y)))
    return ans,ct
