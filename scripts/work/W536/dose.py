"""One shared context per edge. Exact half histograms and paired background."""
from collections import Counter
import json,time
from screen import OUT,seed,load,graph,runs,profiles,matrices,quartiles,permute,test
from replay import replay

def construct(x,holes,edges,dose,case):
    arm=f'dose-{dose}'
    rng=seed(arm,case)
    free=[[(p,i) for p,a,b in runs(x,holes) if (p>=5)==h for i in range(a,b)] for h in range(2)]
    triple=[[(p,i) for p,a,b in runs(x,holes) if (p>=5)==h for i in range(a+1,b-1,3)] for h in range(2)]
    actual=[Counter(x[p][i] for p,i in loc) for loc in free]
    restarts=Counter()
    for attempt in range(1000):
        pool=[(i,j) for z,_ in edges for a,b in z for i,j in [(a,b),(b,a)] if actual[0][i] and actual[1][j]]
        rng.shuffle(pool)
        used=set()
        pairs=[]
        for i,j in pool:
            if i not in used and j not in used:
                pairs.append((i,j))
                used.update([i,j])
                if len(pairs)==dose:
                    break
        if len(pairs)<dose:
            restarts['matching']+=1
            continue
        common=[v for v in (actual[0]&actual[1]).elements() if v not in used]
        if len(common)<2*dose:
            restarts['flanks']+=1
            continue
        f=rng.sample(common,2*dose)
        y=[m[:] for m in x]
        slots=[]
        for h in [0,1]:
            left=actual[h].copy()
            taken=set()
            places=rng.sample(triple[h],dose)
            slots.append(places)
            for k,(p,i) in enumerate(places):
                block=[f[2*k],pairs[k][h],f[2*k+1]]
                y[p][i-1:i+2]=block
                for j,v in enumerate(block):
                    taken.add((p,i+j-1))
                    left[v]-=1
            assert min(left.values())>=0
            remaining=[pos for pos in free[h] if pos not in taken]
            filler=list(left.elements())
            assert len(filler)==len(remaining)
            for trial in range(200):
                rng.shuffle(filler)
                for (p,i),v in zip(remaining,filler):
                    y[p][i]=v
                if all(all(u!=v for u,v in zip(m,m[1:])) for p,m in enumerate(y) if (p>=5)==h):
                    break
            else:
                restarts['fill_or_join']+=1
                break
        else:
            neg=[m[:] for m in y]
            shuffled=[j for i,j in pairs]
            rng.shuffle(shuffled)
            for (p,i),v in zip(slots[1],shuffled):
                neg[p][i]=v
            for z in [y,neg]:
                assert all(all(a!=b for a,b in zip(m,m[1:])) for m in z)
                assert [Counter(z[p][i] for p,i in loc) for loc in free]==actual
                assert all(z[p][i]==x[p][i] for p in range(9) for i in holes[p])
            for k,((p,i),(q,j)) in enumerate(zip(*slots)):
                assert (y[p][i],y[q][j])==pairs[k]
                assert y[p][i-1:i+2:2]==y[q][j-1:j+2:2]==neg[q][j-1:j+2:2]
            return y,neg,dict(restarts=restarts,slots=slots,pairs=pairs,shuffled=shuffled,flanks=f)
    raise RuntimeError('generation cap')

def evaluate(x,holes,edges,dose,case):
    a,b,receipt=construct(x,holes,edges,dose,case)
    mats=[]
    for z in (a,b):
        h,count=profiles(z,holes)
        mats.extend(matrices(h))
    groups=quartiles(count)
    arm=f'dose-{dose}'
    rng=seed(arm+'-null',case)
    # Index flattened matrices via permuted edge endpoints.
    w=[(i,j,(1 if typ==0 else -len(z)/len(p))/187)
       for z,p in edges for typ,g in enumerate([z,p]) for i,j in g]
    def calc(q):
        u,v,s,t=mats
        l=r=m=n=0.
        for i,j,weight in w:
            x,y=q[i],q[j]
            l+=u[x][y]*weight
            r+=v[x][y]*weight
            m+=s[x][y]*weight
            n+=t[x][y]*weight
        return [l,r,m,n]
    obs=calc(range(83))
    null=[calc(permute(groups,rng)) for _ in range(199)]
    for i,(tag,z) in enumerate([('positive',a),('negative',b)]):
        row=test(obs[i*2:i*2+2],[r[i*2:i*2+2] for r in null])
        receipt[tag]=row
        row['error']=replay(z,holes,edges,arm,case,dict(groups=groups,**row))
    return receipt

if __name__=='__main__':
    start=time.perf_counter()
    x,holes,values=load()
    edges=graph(values)
    result={}
    for d in [4,8,16,24]:
        rows=[evaluate(x,holes,edges,d,c) for c in range(24)]
        result[d]=rows
        print(d,[sum(r[a]['hit'] for r in rows) for a in ('positive','negative')],
              sum((Counter(r['restarts']) for r in rows),Counter()),time.perf_counter()-start,flush=True)
    result['seconds']=time.perf_counter()-start
    (OUT/'dose.json').write_text(json.dumps(result,separators=(',',':'))+'\n')
