"""Preserve the two lock words through arbitrary outer omissions."""
import itertools as it
import time, json
from collections import Counter
import link as c


def bounds(f):
    return f.index(False),len(f)-f[::-1].index(False)


def anchors(a,b,rows):
    l,r=bounds(a[1]);u,v=bounds(b[1])
    assert u==0
    lock=a[0][l:r]+b[0][:v]
    assert set(a[0][l:r])&set(b[0][:v])
    ref=c.base.code(lock)
    for p,x in enumerate(rows):
        for i in range(len(x)-(r-l)+1):
            for q,y in enumerate(rows):
                if p==q:continue
                for j in range(len(y)-v+1):
                    if x[i]!=y[j]:continue
                    z=x[i:i+r-l]+y[j:j+v]
                    if c.base.code(z)==ref:yield p,i,q,j


def impacts(a,b):
    s,f=a;t,g=b
    return {j:[i for i in range(len(s)) if f[i] and s[i]==t[j]]
            for j in range(len(t)) if g[j] and t[j] in {v for v,h in zip(s,f) if h}}


def possible(a,b,rows,anchor,ix,cut):
    p,i,q,j=anchor
    x,y=rows[p],rows[q]
    # All A sources for these transfers precede LUKKO.
    hits={}
    for z,choices in ix.items():
        edges=[]
        for w in choices:
            for d in range(1,min(cut-w,i)+1):
                for h in range(3,min(len(y)-j,z+1)):
                    if x[i-d]==y[j+h]:edges.append((w,z,i-d,j+h))
        if edges:hits[z]=edges
    if len(hits)<4:return
    def visit(edges,ref,values):
        if len(edges)==4:
            yield edges
            return
        prev=edges[-1][1] if edges else -1
        for z,group in hits.items():
            if z<=prev: continue
            for w,_,xx,yy in group:
                if edges and not 0<yy-edges[-1][3]<=z-prev:continue
                if any(not (w==r and xx==u or w<r and 0<u-xx<=r-w or w>r and 0<xx-u<=w-r)
                       for r,_,u,_ in edges):continue
                key=b[0][z]; value=x[xx]
                if any((v==key)!=(y0==value) for v,y0 in zip(ref,values)):continue
                yield from visit(edges+[(w,z,xx,yy)],ref+[key],values+[value])
    yield from visit([],a[0][cut:cut+3]+b[0][:3],x[i:i+3]+y[j:j+3])


def reduce_menu(a,b,rows):
    start=time.monotonic()
    ix=impacts(a,b)
    cut=bounds(a[1])[0]
    cnt=0
    feasible={}
    if cut==14:assert all(w<cut for opts in ix.values() for w in opts)
    for z in anchors(a,b,rows):
        cnt+=1
        if cut!=14:continue
        support=list(possible(a,b,rows,z,ix,cut))
        if support:feasible[z]=support
    print('anchors',cnt,'surviving',len(feasible),'supports',sum(map(len,feasible.values())),time.monotonic()-start,flush=True)
    return cnt,feasible


from lines import Index


def fixed_forms(words,width,lock):
    t,f=c.tokens(words,width,lock)
    start,end=bounds(f)
    groups=[i for i,w in enumerate(words) for j in range(0,len(w),width)]
    crop=[tuple(range(i,j)) for i in range(start+1) for j in range(end,len(t)+1)]
    word=[tuple(i for i,g in enumerate(groups) if m>>g&1) for m in range(64) if m>>lock&1]
    return crop,word


def project(a,ids):
    return tuple(a[0][i] for i in ids)


def local(a,row,anchor,choices):
    start,end=bounds(a[1])
    out=[]
    for ids in choices:
        j=anchor-ids.index(start)
        if j<0 or j+len(ids)>len(row):continue
        s=project(a,ids)
        x=tuple(row[j:j+len(ids)])
        if c.base.code(s)==c.base.code(x):out.append((ids,j,s,x))
    return out


def complete(a,row,anchor,pins):
    start,end=bounds(a[1])
    pins=dict(pins)
    pins.update({i:anchor+i-start for i in range(start,end)})
    # A monotone selection can omit only within the spaces between pins.
    keys=sorted(pins)
    parts=[]
    for i,j in zip(keys,keys[1:]):
        d=pins[j]-pins[i]
        parts.append([seq+(j,) for seq in it.combinations(range(i+1,j),d-1)])
    first,last=keys[0],keys[-1]
    parts.insert(0,[seq+(first,) for n in range(min(first,pins[first])+1)
                    for seq in it.combinations(range(first),n)])
    parts.append([seq for n in range(min(len(a[0])-last-1,len(row)-1-pins[last])+1)
                  for seq in it.combinations(range(last+1,len(a[0])),n)])
    return local(a,row,anchor,(sum(z,()) for z in it.product(*parts)))


def combine(a,b,left,right):
    idx=Index(sorted(right,key=lambda z:z[1]))
    for ii,j,t,x in left:
        for kk,l,u,y in idx.match(t,x):
            assert c.base.code(t+u)==c.base.code(x+y)
            outside={a[0][i] for i in ii if a[1][i]}
            if sum(b[1][k] and b[0][k] in outside for k in kk)>=4:
                yield ii,j,kk,l


def measure(a,b,x,width,words):
    n,feasible=reduce_menu(a,b,x)
    result=dict(anchors=n,feasible=len(feasible),support=sum(map(len,feasible.values())))
    if width==1:
        assert n==0
        return result
    for name,lopts,ropts in zip(['crop','word','all'],(*fixed_forms(words[0],width,4),None),
                              (*fixed_forms(words[1],width,0),None)):
        counts=Counter();first=None;best=-1
        for anchor in anchors(a,b,x) if lopts else feasible:
            p,i,q,j=anchor
            hits=set()
            if lopts:
                left=local(a,x[p],i,lopts)
                right=local(b,x[q],j,ropts)
                hits.update(combine(a,b,left,right))
            else:
                for edges in feasible[anchor]:
                    left=complete(a,x[p],i,[(w,u) for w,z,u,v in edges])
                    right=complete(b,x[q],j,[(z,v) for w,z,u,v in edges])
                    hits.update(combine(a,b,left,right))
            for ii,k,jj,l in sorted(hits):
                size=len(ii)+len(jj)
                counts[size]+=1
                if size>best:best=size;first=[p,k,ii,q,l,jj]
        result[name]=dict(hist=counts,best=best,first=first)
        print(name,result[name],flush=True)
    return result


def plants(words):
    a,b=c.menu(words)[1]
    for i in range(1,25):
        r=c.rng('abbreviate',i)
        symbols=r.sample(range(83),83)
        names={};rows=[];ids=[]
        ix=impacts(a,b)
        target=r.sample(list(ix),4)
        src={r.choice(ix[k]) for k in target}
        for z,required in [(a,src),(b,target)]:
            seq=tuple(j for j,f in enumerate(z[1]) if not f or j in required or r.randrange(2))
            ids.append(seq)
            rows.append([names.setdefault(z[0][j],symbols[len(names)]) for j in seq])
        anchor=(0,ids[0].index(14),1,0)
        assert anchor in anchors(a,b,rows)
        for edges in possible(a,b,rows,anchor,ix,14):
            if all(w in ids[0] and z in ids[1] and ids[0][u]==w and ids[1][v]==z for w,z,u,v in edges):
                left=complete(a,rows[0],anchor[1],[(w,u) for w,z,u,v in edges])
                right=complete(b,rows[1],0,[(z,v) for w,z,u,v in edges])
                assert (ids[0],0,ids[1],0) in combine(a,b,left,right)
                break
        else:raise AssertionError


if __name__=='__main__':
    start=time.monotonic()
    words=c.source()
    plants(words)
    rows=c.base.eyes()
    arms=[measure(a,b,rows,width,words) for width,(a,b) in enumerate(c.menu(words),1)]
    (c.OUT/'shorten.json').write_text(json.dumps(dict(arms=arms,seconds=time.monotonic()-start),indent=1)+'\n')
