"""Sensitivity when each side has an independently sampled uniform support."""
from screen import OUT,seed,load,graph,runs,profiles,quartiles,permute,test,K
from replay import replay
from math import sqrt
from statistics import median
import time,json

def generate(x,holes,edges,arm,c,w):
    rng=seed(arm,c)
    pool=sorted(e for z,_ in edges for e in z)
    rng.shuffle(pool)
    pairs=[]
    used=set()
    for i,j in pool:
        if i not in used and j not in used:
            used.update([i,j])
            pairs.append((i,j))
            if len(pairs)==16:
                break
    assert len(pairs)==16
    outside=sorted(set(K)-used)
    draw=lambda:(rng.sample(outside,w),rng.sample(outside,w))
    supports={}
    for i,j in pairs:
        supports[i]=draw()
        supports[j]=supports[i] if arm.endswith('positive') else draw()
    y=[m[:] for m in x]
    for p,a,b in runs(x,holes):
        m=y[p]
        while a<b:
            if b-a>=3:
                v=rng.choice(rng.choice(pairs))
                l,r=supports[v]
                block=[rng.choice(l),v,rng.choice(r)]
            else:
                block=[rng.choice(outside)]
            if block[0]==m[a-1] or (a+len(block)==b<len(m) and block[-1]==m[b]):
                continue
            m[a:a+len(block)]=block
            a+=len(block)
    assert all(all(i!=j for i,j in zip(m,m[1:])) for m in y)
    return y

def repeat_rate(h):
    output=[]
    for a,b in h:
        active=[(i,j) for i,j in zip(a,b) if any(i) and any(j)]
        output.append(sum(sum(x*y for x,y in zip(i,j))/(sum(i)*sum(j)) for i,j in active)/len(active))
    return output

def evaluate(y,holes,edges,arm,c):
    h,count=profiles(y,holes)
    groups=quartiles(count)
    # Represent only nonzero similarities and intersect with renamed graph.
    common={}
    for d,side in enumerate(h):
        norm=[[sqrt(sum(x*x for x in row)) or 1 for row in m] for m in side]
        for k in K:
            a,b=[[(i,row[k]/n) for i,(row,n) in enumerate(zip(m,s)) if row[k]] for m,s in zip(side,norm)]
            for i,u in a:
                for j,v in b:
                    if i!=j:
                        e=(min(i,j),max(i,j))
                        common.setdefault(e,[0.,0.])[d]+=u*v/2
    sparse=[(i,j,l,r) for (i,j),(l,r) in common.items()]
    weights=[[0.]*83 for i in K]
    for z,p in edges:
        for i,j in z:
            weights[i][j]=weights[j][i]=1/187
        for i,j in p:
            weights[i][j]=weights[j][i]=-len(z)/len(p)/187
    def calc(q):
        inv=[0]*83
        for i,j in enumerate(q):
            inv[j]=i
        a=b=0
        for i,j,l,r in sparse:
            w=weights[inv[i]][inv[j]]
            if w:
                a+=w*l
                b+=w*r
        return [a,b]
    rng=seed(arm+'-null',c)
    result=test(calc(K),[calc(permute(groups,rng)) for _ in range(199)])
    result['repeat']=repeat_rate(h)
    if c==0:
        result['error']=replay(y,holes,edges,arm,c,dict(groups=groups,**result))
    return result

if __name__=='__main__':
    start=time.perf_counter()
    x,holes,values=load()
    edges=graph(values)
    result=dict(eye_repeat=repeat_rate(profiles(x,holes)[0]))
    print(result,flush=True)
    for w in [1,2,4,8,16,32]:
        for tag in ['positive','negative']:
            arm=f'width-{w}-{tag}'
            rows=[evaluate(generate(x,holes,edges,arm,c,w),holes,edges,arm,c) for c in range(48)]
            result[arm]=rows
            print(arm,[sum(r['hit'] for r in rows[i:i+24]) for i in (0,24)],
                  list(map(median,zip(*(r['repeat'] for r in rows)))),time.perf_counter()-start,flush=True)
    result['seconds']=time.perf_counter()-start
    (OUT/'width.json').write_text(json.dumps(result,separators=(',',':'))+'\n')
