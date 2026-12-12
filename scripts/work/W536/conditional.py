"""Panel-conditioned shuffling with complete-panel rejection for double joins."""
import time,json
from math import sqrt
from collections import Counter
from screen import OUT,seed,load,graph,runs,plant,test,score
from replay import sparse

def sampler(x,holes,rng,rejections):
    free=[[i for i in range(len(m)) if i not in holes[p]] for p,m in enumerate(x)]
    values=[[m[i] for i in cells] for m,cells in zip(x,free)]
    def draw():
        y=[]
        for p,m in enumerate(x):
            z=m[:]
            for t in range(100000):
                v=values[p][:]
                rng.shuffle(v)
                for i,u in zip(free[p],v):
                    z[i]=u
                if all(i!=j for i,j in zip(z,z[1:])):
                    break
            else:
                raise RuntimeError('panel rejection limit')
            rejections[p]+=t
            assert sorted(z)==sorted(m) and all(z[i]==m[i] for i in holes[p])
            y.append(z)
        return y
    return draw

def scorer(x,holes,edges):
    adj=[(p,i) for p,a,b in runs(x,holes) for i in range(a,b-1)]
    terms=[(i,j,(1 if typ==0 else -len(z)/len(p))/374) for z,p in edges for typ,g in enumerate((z,p)) for i,j in g]
    def calc(y):
        bins=[[{} for _ in range(83)] for _ in range(4)]
        for p,i in adj:
            u,v=y[p][i:i+2]
            k=int(p>4)
            l,r=bins[k][v],bins[k+2][u]
            l[u]=l.get(u,0)+1
            r[v]=r.get(v,0)+1
        def unit(hist):
            norm=sqrt(sum(v*v for v in hist.values()))
            return {k:v/norm for k,v in hist.items()}
        def dot(a,b):
            return sum(a[k]*b[k] for k in a.keys() & b.keys())
        out=[]
        for k in [0,2]:
            a,b=map(lambda rows:list(map(unit,rows)),bins[k:k+2])
            out.append(sum(w*(dot(a[i],b[j])+dot(a[j],b[i])) for i,j,w in terms))
        return out
    return calc

if __name__=='__main__':
    start=time.perf_counter()
    x,holes,values=load()
    edges=graph(values)
    calc=scorer(x,holes,edges)
    primary=json.loads((OUT/'primary.json').read_text())
    res={}
    for arm in ['positive','negative','eye']:
        eye=arm=='eye'
        rows=[]
        for c in range(1 if eye else 24):
            y=x if eye else plant(x,holes,edges,arm,c)[0]
            ref=primary['eye'] if eye else primary[arm][c]
            obs=calc(y)
            assert max(abs(u-v) for u,v in zip(obs,ref['observed']))<1e-13
            rejected=[0]*9
            draw=sampler(y,holes,seed('N-'+arm,c),rejected)
            null=[]
            err=0
            for i in range(999 if eye else 199):
                z=draw()
                v=calc(z)
                if eye:
                    _,mats=sparse(z,holes)
                    err=max(err,max(abs(score(m,edges)-u) for m,u in zip(mats,v)))
                null.append(v)
            assert err<1e-13
            row=dict(test(obs,null),rejections=rejected)
            if eye:
                print(row,err)
                row.update(null=null,error=err)
            rows.append(row)
        res[arm]=rows
        print(arm,sum(r['hit'] for r in rows),time.perf_counter()-start,flush=True)
    res['seconds']=time.perf_counter()-start
    (OUT/'conditional.json').write_text(json.dumps(res,separators=(',',':'))+'\n')
