from inputs import *
from screen import verify
from time import perf_counter

def pack(v,j,parts,r):
    # randomize blocks in descending length order, allocate to longest spaces
    spare=[list(range(l,h)) for l,h in runs[j]]
    blocks=parts.copy()
    r.shuffle(blocks)
    q=v.copy()
    rem=Counter(v[i] for i in free[j])
    for block in sorted(blocks,key=len,reverse=True):
        space=max(spare,key=len)
        if len(space)<len(block):return
        for x in block:
            rem[x]-=1
            q[space.pop(0)]=x
    assert min(rem.values())>=0
    rest=list(rem.elements())
    r.shuffle(rest)
    for row in spare:
        for i in row:q[i]=rest.pop()
    if clean(q):return q

def witness(p,j,both):
    r=rng('both' if both else 'west',j)
    e,w=hist(p)[j:j+2]
    d={x:min((1 if both else 2)*e[x],w[x]) for x in sorted(e.keys()&w.keys())}
    cap=sum(d.values())//2
    for attempt in range(100000):
        z=d.copy()
        if sum(z.values())%2:z[r.choice(list(z))]-=1
        ends=[];middle=[]
        for x,n in z.items():
            if both:ends.extend([x]*n)
            else:
                middle.extend([x]*(n//2))
                ends.extend([x]*(n%2))
        r.shuffle(ends)
        chains=[ends[k:k+2] for k in range(0,len(ends),2)]
        for x in middle:r.choice(chains).insert(1,x)
        pairs=[(b,a) for s in chains for a,b in zip(s,s[1:])]
        if len(set(pairs))!=cap or any(a==b for a,b in pairs):continue
        a=pack(p[j],j,chains,r)
        b=pack(p[j+1],j+1,pairs,r)
        if not a or not b:continue
        q=p.copy()
        q[j:j+2]=a,b
        verify(p,q)
        log=[]
        for k,edges in [(j,[(y,x) for x,y in pairs]),(j+1,pairs)]:
            # blocks start at even offsets on sides packing single pairs
            used=set()
            for u,v in edges:
                idx=next(i for l,h in runs[k] for i in range(l,h-1,2 if both or k>j else 1)
                         if q[k][i:i+2]==[u,v] and i not in used and i+1 not in used)
                if both or k>j:used.update([idx,idx+1])
                log.append(idx)
        return dict(maximum=cap,attempt=attempt+1,positions=log,free_values=[[q[k][i] for i in free[k]] for k in (j,j+1)])
    raise RuntimeError('unresolved')

if __name__=='__main__':
    t=perf_counter()
    p=load()
    result={}
    for mode in ('both','west'):
        result[mode]=[witness(p,j,mode=='both') for j in range(0,8,2)]
        print(mode,[(x['maximum'],x['attempt']) for x in result[mode]])
    result['seconds']=perf_counter()-t
    (out/'capacity.json').write_text(json.dumps(result)+'\n')
