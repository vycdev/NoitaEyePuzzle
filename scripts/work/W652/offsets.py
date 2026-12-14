from test652 import *
from operator import eq

def bits(indices):
    a=0
    for i in indices:a|=1<<i
    return a

def ones(a):
    while a:
        b=a&-a
        yield b.bit_length()-1
        a^=b

def verify_tiny():
    # 3 exits, 2 colors: any pair, no triple. Dual for arrivals.
    count=0
    for flip in range(2):
        for size in range(1,5):
            for m in range(2):
                dom={i:[[(c,*((i,9) if flip else (9,i)))] for c in 'AB'] for i in range(size)}
                ok=any(sorted_check(sum(t,[]))[m][0]==size for t in it.product(*dom.values()))
                assert ok==(size<=2)==(join(dom,m)[0]!=None)
                count+=1
    for lang in ('EN','FI'):
        runs=book(lang)
        sets=[list(choices(runs,n)) for n in lens]
        for k in range(12):
            g=rng(lang,k)
            texts=[s[0 if k==0 else -1 if k==1 else g.randrange(len(s))][1] for s in sets]
            alphabet=sorted(set(''.join(texts)))
            delta=dict(zip(alphabet,g.sample(range(1,83),len(alphabet))))
            for s in texts:
                x=list(it.accumulate((delta[c] for c in s),lambda u,d:(u+d)%83,initial=66))
                assert scan(x,[(0,s)])==[[(len(s),-1,-1)]]*2
                for d in range(3):
                    # isolated single pair violation, in either direction
                    y=[[0,1,0,2],[0,2,1,2],[0,1,0,1]][d]
                    z='ABA' if d<2 else 'ABC'
                    a=scan(y,[(0,z)])
                    assert [v[0] for v in a]==sorted_check(triples(y,z))
                    assert a[1][0]==(2,0,d)
    return count

def offset_scan(runs):
    # byte-spaced bits: bit 8*i is start i. Boundary mask per length.
    text=''.join(s for r in runs for _,s in r)
    xpaths=paths()
    eqmask={}
    panels=[];allsets=[[],[]]
    for p,x in enumerate(xpaths):
        n=len(x)-1
        valid=b''.join(b'\1'*(len(s)-n+1)+bytes(n-1) for s in (''.join(y for _,y in r) for r in runs))
        assert len(valid)==len(text)
        legal=int.from_bytes(valid,'little')
        live=[legal,legal];first=[{},{}]
        for i,j,d in edges(x):
            gap=i-j
            if gap not in eqmask:
                eqmask[gap]=int.from_bytes(bytes(map(eq,text,text[gap:])),'little')
            equal=eqmask[gap]>>(8*j)
            fail=equal if d!=2 else ~equal
            for m in range(int(d==2),2):
                first[m][i,j,d]=live[m]&fail
                live[m]&=~fail
        opts=list(choices(runs,n,True))
        assert len(opts)==valid.count(1)
        direct=scan(x,opts)
        row=[]
        for m in range(2):
            # reconstruct offset-specific codes separately from the bit masks
            idx=[k for k,b in enumerate(valid) if b]
            groups={}
            for k,h in zip(idx,direct[m]):
                groups.setdefault(h,[]).append(k)
            first[m][n,-1,-1]=live[m]
            for h,mask in first[m].items():
                a=bytearray(len(text))
                for k in groups.pop(h,[]):a[k]=1
                assert int.from_bytes(a,'little')==mask
            assert not groups
            hits=[opt for opt,h in zip(opts,direct[m]) if h[0]==n]
            for _,s in hits:complete(triples(x,s),m)
            allsets[m].append(hits)
            row.append(dict(total=len(idx),hits=len(hits),distinct=len(set(s for _,s in hits)),
                            prefix=max(h[0] for h in direct[m]),starts=[a for a,_ in hits]))
        print(names[p],[r['hits'] for r in row],flush=True)
        panels.append(row)
    return panels,allsets

def relations(opts,m):
    xs=paths()
    rel={};counts=[]
    for a,b in it.combinations(range(9),2):
        aa,bb=opts[a],opts[b]
        ma=[0]*len(aa);mb=[0]*len(bb)
        if aa and bb:
            used={}
            for j,(_,s) in enumerate(bb):
                for i,c in enumerate(s):
                    used[i,c]=used.get((i,c),0)|(1<<j)
            rules=[]
            for i,(u,v) in enumerate(zip(xs[a],xs[a][1:])):
                for k,(w,z) in enumerate(zip(xs[b],xs[b][1:])):
                    if (u==w)!=(v==z):rules.append((i,k,False))
                    elif m and u==w:rules.append((i,k,True))
            for i,(_,s) in enumerate(aa):
                ok=(1<<len(bb))-1
                for j,k,same in rules:
                    mask=used.get((k,s[j]),0)
                    ok&=mask if same else ~mask
                    if not ok:break
                ma[i]=ok
                for j in ones(ok):mb[j]|=1<<i
            # second algorithm: compare total distinct projections in unions
            def projections(x,items):
                for _,s in items:
                    t=set(triples(x,s))
                    yield [t,{(c,u) for c,u,v in t},{(c,v) for c,u,v in t},{(u,v) for c,u,v in t}]
            bs=list(projections(xs[b],bb))
            for i,ar in enumerate(projections(xs[a],aa)):
                for j,br in enumerate(bs):
                    def merged(k):return len(ar[k])+len(br[k])-len(ar[k]&br[k])
                    size=merged(0)
                    assert bool(ma[i]>>j&1)==all(merged(k)==size for k in range(1,3+m))
        rel[a,b]=ma;rel[b,a]=mb
        counts.append([a,b,len(aa)*len(bb),sum(bin(z).count('1') for z in ma)])
    return rel,counts

def solve(opts,m):
    rel,counts=relations(opts,m)
    xs=paths()
    good=[];bad=[];caps=[];nodes=0
    def visit(rest,sel):
        nonlocal steps
        if steps==2000000:raise TimeoutError
        steps+=1
        if not rest:return sel
        a=min(rest,key=lambda i:(bin(rest[i]).count('1'),i))
        for j in ones(rest[a]):
            sub={b:mask&rel[a,b][j] for b,mask in rest.items() if b!=a}
            if all(sub.values()):
                ans=visit(sub,sel+[(a,j)])
                if ans is not None:return ans
    for k in range(1,10):
        for p in it.combinations(range(9),k):
            if any(set(q)<=set(p) for q in bad):continue
            steps=0
            try:ans=visit({a:(1<<len(opts[a]))-1 for a in p},[])
            except TimeoutError:caps.append(p);continue
            nodes+=steps
            if ans is None:bad.append(p)
            else:
                complete(sum((triples(xs[i],opts[i][j][1]) for i,j in ans),[]),m)
                good.append((p,sorted(ans)))
    return dict(maximal=[a for p,a in good if not any(set(p)<set(q) for q,_ in good)],
                minimal=bad,caps=caps,nodes=nodes,pairs=counts)

if __name__=='__main__':
    start=time.monotonic()
    report={'extra_tiny':verify_tiny()}
    for lang,clean in [('EN',False),('FI',False),('EN',True)]:
        label=lang+('clean' if clean else '')
        panels,sets=offset_scan(book(lang,clean))
        report[label]=dict(panels=panels,joins=[solve(s,m) for m,s in enumerate(sets)])
        print(label,[r['maximal'] for r in report[label]['joins']],flush=True)
        report['seconds']=time.monotonic()-start
        (O/'offsets.json').write_text(json.dumps(report)+'\n')
