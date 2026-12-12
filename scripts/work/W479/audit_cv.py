from cv import *

def replay_chain(z,fold,seed):
    # Rebuild first chain. Evaluate changes from individual incident edges.
    lim=(1<<64)-1
    def draw():
        nonlocal seed
        seed=(seed+0x9e3779b97f4a7c15)&lim
        x=seed
        x=((x^(x>>30))*0xbf58476d1ce4e5b9)&lim
        x=((x^(x>>27))*0x94d049bb133111eb)&lim
        return x^(x>>31)
    def index(n):return (draw()>>32)*n>>32
    h=[k//21 for k in range(K)]
    for k in range(1,K):
        j=index(k+1)
        h[k],h[j]=h[j],h[k]
    adj=[[] for _ in h]
    seen=set()
    for j,row in enumerate(z.tolist()):
        if j==fold:continue
        seen.update(row)
        for a,b in zip(row,row[1:]):
            if min(a,b)>=0:
                adj[a].append(b)
                adj[b].append(a)
    out=[]
    for step in range(1,16385):
        a,b=index(K),index(K-1)
        b+=b>=a
        u=((draw()>>11)+.5)/2**53
        gain=0
        if h[a]!=h[b]:
            for x,y in [(a,b),(b,a)]:
                for t in adj[x]:
                    if t!=y:gain+=(h[t]==h[y])-(h[t]==h[x])
        if u<=(.65*62/(.35*20))**gain:
            h[a],h[b]=h[b],h[a]
        if step>8192 and step%512==0:
            out.append([v if k in seen else -1 for k,v in enumerate(h)])
    return np.array(out)

def check_one(z,h):
    valid=h[0]>=0
    assert np.all((h>=0)==valid)
    fields=[int(x) if x>=0 and valid[x] else None for x in z]
    edges=[(a,b) for a,b in zip(fields,fields[1:]) if None not in (a,b)]
    v=[x for x in fields if x is not None]
    # Matrix of frequencies of coassignment under saved draws.
    P=sum((h==g).T.astype(float)@(h==g) for g in range(4))/len(h)
    observed=sum(P[a,b] for a,b in edges)
    expected=(P[np.ix_(v,v)].sum()-len(v))*len(edges)/(len(v)*(len(v)-1))
    c=np.bincount(v,minlength=K)
    i,j=np.where(np.triu(valid[:,None]&valid,1))
    d=abs(c[i]-c[j])
    return [observed-expected,len(edges),np.average(d,weights=1-P[i,j])-np.average(d,weights=P[i,j])]

def audit(rows):
    maxerr=0
    checks=chains=0
    for r in rows:
        d=np.load(TMP/"{}-{}.npz".format(r['kind'],r['i']))
        z,h,t,out=d['z'],d['saved'],d['truth'],d['out']
        for k,packet in enumerate(z):
            for j in range(9):
                if r['kind']=='cv-eye' or (r['kind']=='cv' and r['i']==0):
                    assert np.array_equal(replay_chain(packet,j,int(seeds[j])),h[k,j,:16])
                    chains+=1
                for m,assign in enumerate([h[k,j]]+([np.where(h[k,j,:1]>=0,t,-1)] if t[0]>=0 else [])):
                    x=check_one(packet[j],assign)
                    maxerr=max(maxerr,max(abs(np.array(x)-out[k,j,m])))
                    checks+=1
        scores=pools(out)
        tail=((scores[len(z):][None]>=scores[:len(z),None]-1e-12).sum(axis=1)+1)/1000
        assert np.allclose(tail,r['p'],atol=1e-13)
    assert maxerr<1e-10
    return dict(maxerr=maxerr,checks=checks,chains=chains)

def table(rows):
    r=[a for a in rows if a['kind']=='cv']
    for k in [0,1]:
        for m in [0,1]:
            s=np.array([a['s'][k][m] for a in r])
            p=np.array([a['p'][k][m] for a in r])
            ok=(s>0)&(p<=.025)
            print(k,m,ok.sum(0),ok.all(1).sum(),np.quantile(s,[0,.5,1],axis=0))
    for a in rows:
        if a['kind']!='cv':print(a)

if __name__=='__main__':
    start=time.monotonic()
    rows=sum([json.loads((OUT/f'cv{i}.json').read_text())['rows'] for i in [0,1]],[])
    stats=audit(rows)
    table(rows)
    stats['seconds']=time.monotonic()-start
    print(stats)
    (OUT/'cv_audit.json').write_text(json.dumps(stats)+'\n')
