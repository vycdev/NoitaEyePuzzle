from screen import *
import struct,subprocess

def exposure(p):
    edge=[set((v[t],v[t+1]) for t in E[i]) for i,v in enumerate(p)]
    diag=[]
    total=[0]*4
    for i,j in pairs:
        if i%2:continue
        row=[]
        for m,A in enumerate(({(b,a) for a,b in edge[j]},edge[j])):
            C=edge[i]&A
            row.append(len(C))
            total[m]+=len(C)
            total[m+2]+=sum(a!=c and b==d for a,b in C for d,c in C)
        if i+1==j:diag.append(row)
    return diag,total

def names_null(p,n):
    groups=[]
    for h in base.hist(p):
        groups.append([sorted(x for x in h if h[x]==k) for k in sorted(set(h.values()))])
    for i in range(n):
        r=rng('names',i)
        q=[]
        tries=[]
        for j,v in enumerate(p):
            w=v[:]
            for a in range(1,100001):
                d={}
                for g in groups[j]:
                    perm=g[:]
                    r.shuffle(perm)
                    d.update(zip(g,perm))
                for t in base.free[j]:w[t]=d[v[t]]
                if base.clean(w):break
            else:raise RuntimeError('cap')
            z={(v[t],w[t]) for t in base.free[j]}
            assert len(z)==sum(map(len,groups[j]))
            q.append(w)
            tries.append(a)
        yield q,tries

def counts(p,n):
    data=[]
    for v,ix in zip(p,base.free):data.extend([len(v),*v,len(ix),*ix])
    data.append(n)
    for i in range(n):
        data.extend(struct.unpack('>8I',hashlib.sha256(f'W616|counts|{i}'.encode()).digest()))
    proc=subprocess.run(['generated/work_W616/counts'],input=' '.join(map(str,data)),text=True,
                        stdout=subprocess.PIPE,check=True)
    lines=proc.stdout.splitlines()
    assert len(lines)==n
    for line in lines:
        z=iter(map(int,line.split()))
        attempts=[next(z) for _ in range(4)]
        q=[[next(z) for _ in v] for v in p]
        assert next(z,None) is None
        yield q,attempts

def main():
    p=base.load()
    diag,obs=exposure(p)
    fixed=[set(range(len(v)))-set(ix) for v,ix in zip(p,base.free)]
    parent=base.hist(p)
    result=dict(diag=diag,exposure=obs)
    for arm,gen in [('counts',counts),('names',names_null)]:
        start=time.monotonic()
        rows=[]
        tries=[]
        for q,a in gen(p,9999):
            assert all(base.clean(v) for v in q) and base.hist(q)==parent
            assert all(q[j][t]==p[j][t] for j in I for t in fixed[j])
            d,X=exposure(q)
            if arm=='counts':assert d==diag
            rows.append([*stats(check(q))[:3],*X])
            tries.append(a)
        result[arm]=dict(rows=[summary(x,y) for x,y in zip([*stats(check(p))[:3],*obs],zip(*rows))],
                         tries=[sum(x) for x in zip(*tries)],maxtry=max(map(max,tries)))
        print(arm,result[arm]['rows'][0],time.monotonic()-start,flush=True)
        save('exposure',result)

if __name__=='__main__':main()
