from offsets import *
from functools import lru_cache

def decision(xs,opts,m,t):
    # opts entries = (location, text, feasible prefix)
    vec=[[z for z in row if z[2]>=min(t,len(z[1]))] for row in opts]
    masks=[]
    for items in vec:
        masks.append([])
        for j in range(min(t,len(items[0][1])) if items else 0):
            by={}
            for i,(_,s,_) in enumerate(items):
                if s[j] not in by:by[s[j]]=bytearray((len(items)+7)//8)
                by[s[j]][i//8]|=1<<(i%8)
            masks[-1].append({c:int.from_bytes(a,'little') for c,a in by.items()})
    rules={}
    for a,b in it.permutations(range(len(xs)),2):
        pairs=[]
        for i,(u,v) in enumerate(zip(xs[a][:t],xs[a][1:])):
            for j,(w,z) in enumerate(zip(xs[b][:t],xs[b][1:])):
                if (u==w)!=(v==z):pairs.append((i,j,False))
                elif m and u==w:pairs.append((i,j,True))
        rules[a,b]=sorted(pairs,key=lambda q:not q[2])
    whole={i:(1<<len(z))-1 for i,z in enumerate(vec)}
    @lru_cache(maxsize=270000)
    def neighbors(a,i,b):
        s=vec[a][i][1]
        ok=whole[b]
        for j,k,same in rules[a,b]:
            mask=masks[b][k].get(s[j],0)
            ok&=mask if same else ~mask
            if not ok:break
        return ok
    steps=0
    def search(rest,sel):
        nonlocal steps
        if not rest:return sel
        a=min(rest,key=lambda i:(bin(rest[i]).count('1'),i))
        for j in ones(rest[a]):
            if steps==2000000:raise TimeoutError
            steps+=1
            sub={}
            for b in rest:
                if b==a:continue
                sub[b]=rest[b]&neighbors(a,j,b)
                if not sub[b]:break
            else:
                found=search(sub,sel+[(a,j)])
                if found is not None:return found
    try:ans=search(whole,[])
    except TimeoutError:ans='cap'
    if ans not in (None,'cap'):
        complete(sum((triples(xs[i][:t+1],vec[i][j][1][:t]) for i,j in ans),[]),m)
        ans=[vec[i][j][0] for i,j in sorted(ans)]
    neighbors.cache_clear()
    return dict(t=t,sizes=list(map(len,vec)),steps=steps,answer=ans)

def preflight():
    stats=Counter()
    for k in range(100):
        g=rng('prefix',k)
        xs=[[0,*g.sample(range(1,6),3)] for _ in range(4)]
        opts=[[(i,''.join(g.choices('ABC',k=3)),3) for i in range(2)] for _ in xs]
        for m in range(2):
            for t in (1,2,3):
                ok=any(sorted_check(sum((triples(x[:t+1],s[:t]) for x,(_,s,_) in zip(xs,v)),[]))[m][0]==4*t for v in it.product(*opts))
                assert ok==(decision(xs,opts,m,t)['answer']!=None)
                stats[str((m,ok))]+=1
    for lang in ('EN','FI'):
        g=rng('prefix'+lang,0)
        runs=book(lang)
        texts=[g.choice(list(choices(runs,n))) for n in lens]
        abc=sorted(set(''.join(s for _,s in texts)))
        delta=dict(zip(abc,g.sample(range(1,83),len(abc))))
        xs=[list(it.accumulate((delta[c] for c in s),lambda u,d:(u+d)%83,initial=66)) for _,s in texts]
        for m in range(2):
            assert decision(xs,[[(a,s,len(s))] for a,s in texts],m,135)['answer']==[a for a,s in texts]
    return dict(stats)

def source(lang,m):
    runs=book(lang)
    opts=[]
    for p,n in enumerate(lens):
        items=list(choices(runs,n))
        raw=array('h')
        raw.frombytes((D/(lang+names[p]+'.bin')).read_bytes())
        assert len(raw)==6*len(items)
        opts.append([(a,s,h) for (a,s),h in zip(items,raw[3*m*len(items)::3])])
    return opts

if __name__=='__main__':
    start=time.monotonic()
    report={'controls':preflight()}
    for lang,m in it.product(('EN','FI'),(1,0)):
        tag=lang+str(m)
        opts=source(lang,m)
        xs=paths()
        lo,hi=0,136
        hist=[]
        while hi-lo>1:
            t=(lo+hi)//2
            row=decision(xs,opts,m,t)
            print(tag,t,row['sizes'],row['steps'],'cap' if row['answer']=='cap' else bool(row['answer']),flush=True)
            hist.append(row)
            if row['answer']=='cap':break
            if row['answer']:lo=t
            else:hi=t
        report[tag]=dict(low=lo,high=hi,tests=hist)
        report['seconds']=time.monotonic()-start
        (O/'prefix.json').write_text(json.dumps(report)+'\n')
