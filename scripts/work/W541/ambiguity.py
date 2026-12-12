"""Same-core alternative framings. Do not select or resample witnesses."""
from capacity import *


def lookup(p,h):
    return {(i+h,j+h) for (i,j),d in G[p].items() if d<=3}


def check(x,p,a,b,t,m):
    i,j=a-t,b-t
    if (i,j) not in G[p] or G[p][i,j]>3:
        return 0
    u,v=x[i:i+12],x[j:j+12]
    if canon(u)==canon(v):
        assert m[p,i,j]&8
        return 1
    tests=[k for k in (0,1,3) if len(set(u[k:k+9]))<=6 and
           canon(u[k:k+9])==canon(v[k:k+9])]
    assert t in tests
    exclusive=tests==[t]
    assert exclusive==(m[p,i,j]=={0:1,1:2,3:4}[t])
    return 3 if exclusive else 2


def run(p,h,data,missing):
    panel=Panel(p)
    digest=hashlib.sha256()
    freq=Counter()
    for i,j,_,_,_,v,q in data['rows']:
        a,b=i+h,j+h
        if v=='?':
            val=missing[i,j]
            if val=='impossible':
                continue
            x=val[-1]
            v=val[:3]
        else:
            seq=tuple(panel.idx[s+k] for s in (a,b) for k in range(9))
            cores=panel.options(seq)[1][0]
            x=panel.realize(i,j,h,cores,rng(f'witness-{p}-{h}-1-{i}',j))[p]
            digest.update(bytes(x))
        mat=local_replay(x,p)
        n,f,z=score(mat)
        assert [mat[p,i,j],n,f]==v
        states=[check(x,p,a,b,t,mat) for t in (0,1,3)]
        assert states[(0,1,3).index(h)]>=2
        freq[''.join(map(str,states))+str(int(n>0 and z>0))]+=1
    assert digest.hexdigest()==data['sha256']
    Panel.options.cache_clear()
    Panel.choices.cache_clear()
    Panel.solve.cache_clear()
    return freq


if __name__=='__main__':
    start=time.monotonic()
    d=json.loads((OUT/'capacity.json').read_text())
    res=json.loads((OUT/'resolve.json').read_text())
    out={}
    for h in (3,1):
        out[h]={}
        total=Counter()
        for name,data in d[str(h)].items():
            p=PANELS.index(name)
            missing={(i,j):v for i,j,v in res[str(h)][name]}
            r=run(p,h,data,missing)
            total.update(r)
            out[h][name]=r
        for sign in ('0','1'):
            print(h,sign,[sum(n for k,n in total.items() if k[3]==sign and min(int(k[1]),int(k[2]))>=t)
                          for t in range(4)],flush=True)
    layout=Counter()
    for p,g in enumerate(G):
        sets=[lookup(p,t) for t in (0,1,3)]
        for pair in set.union(*sets):
            layout[''.join(str(int(pair in s)) for s in sets)]+=1
    out['layout']=layout
    out['seconds']=time.monotonic()-start
    print(layout,out['seconds'])
    (OUT/'ambiguity.json').write_text(json.dumps(out,indent=2)+'\n')
