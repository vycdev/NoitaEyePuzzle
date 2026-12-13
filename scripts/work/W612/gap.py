"""Branch on anonymous connected pieces within the exact integer price budget."""
from exempt import *
raw=json.loads((OUT/'exempt.json').read_text())['True']
y,w,scale=raw['y'],raw['w'],raw['scale']
lower=raw['raw']-sum(y)

def problem():
    rows=[tuple(map(int,l.split())) for l in bulk.read_text().splitlines()]+[(x,) for x in range(83)]
    price=Counter()
    for e,p in zip(pairs,w):price[e]+=p
    slacks=[sum(y[x] for x in r)-sum(price[e] for e in combinations(r,2)) for r in rows]
    opts=[]
    for g,ee in zip(groups,inc):
        d=patterns(g,ee)
        v={m:scale*k+sum(w[i] for i in m) for m,k in d.items()}
        z=min(v.values())
        opts.append(sorted((t-z,set(m),d[m]) for m,t in v.items()))
    return rows,slacks,opts

def search(data,target,cap,subset=None):
    rows,slacks,opts=data
    budget=scale*target-lower
    incidence=[[] for _ in range(83)]
    for j,g in enumerate(groups):
        for x in {ranks[i] for i in g}:incidence[x].append(j)
    charges=[]
    for i,r in enumerate(rows):
        if slacks[i]>budget or subset is not None and i not in subset:continue
        effects={}
        forced=slacks[i]
        for j in set(chain(*(incidence[x] for x in r))):
            mask=0
            intersects=[(k,set(pairs[k])<=set(r)) for k in inc[j] if set(r).intersection(pairs[k])]
            for h,(v,m,_) in enumerate(opts[j]):
                if v>budget:break
                if all((k in m)==z for k,z in intersects):mask|=1<<h
            if not mask:break
            effects[j]=mask
            forced+=opts[j][(mask&-mask).bit_length()-1][0]
            if forced>budget:break
        else:charges.append((forced,i,effects))
    charges.sort()
    print('target',target,'eligible',len(charges),flush=True)
    by_sign=[0]*83
    for bit,(_,i,_) in enumerate(charges):
        for x in rows[i]:by_sign[x]|=1<<bit
    allowed=[(1<<len(z))-1 for z in opts]
    stats=Counter()
    def dfs(left,avail,free,chosen):
        stats['nodes']+=1
        if stats['nodes']%2000==0:pace()
        if stats['nodes']>cap:raise TimeoutError
        if not left:
            stats['leaves']+=1
            keep=[r for r in chosen if len(r)>1]
            sol=complete(keep,True,'joint-gap',tries=5)
            if sol:
                ex=exceptions(sol['cover'])
                if len(ex)<=target:return dict(**sol,exceptions=ex)
            return
        x=min(left,key=lambda x:(by_sign[x]&avail).bit_count())
        choices=by_sign[x]&avail
        while choices:
            bit=choices&-choices
            choices-=bit
            _,i,effects=charges[bit.bit_length()-1]
            rem=free-slacks[i]
            if rem<0:continue
            mods=[]
            for j,mask in effects.items():
                a=allowed[j]
                b=a&mask
                if not b:break
                if b!=a:
                    rem-=opts[j][(b&-b).bit_length()-1][0]-opts[j][(a&-a).bit_length()-1][0]
                    if rem<0:break
                    mods.append((j,a))
                    allowed[j]=b
            else:
                r=rows[i]
                sub=avail
                for z in r:sub&=~by_sign[z]
                hit=dfs(left.difference(r),sub,rem,chosen+[r])
                if hit:return hit
            for j,old in mods:allowed[j]=old
    try:
        witness=dfs(set(range(83)),(1<<len(charges))-1,budget,[])
        reason='witness' if witness else ('exhausted' if not stats['leaves'] else 'uncompleted')
    except TimeoutError:
        reason='cap';witness=None
    print(reason,stats,flush=True)
    return dict(reason=reason,stats=stats,witness=witness)

if __name__=='__main__':
    t=time.monotonic()
    data=problem()
    out={}
    for target in range(123,126):
        r=out[target]=search(data,target,30000)
        save('gap',out)
        if r['reason']!='exhausted':break
    print(time.monotonic()-t)
