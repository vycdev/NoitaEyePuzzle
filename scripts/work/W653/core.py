from local import *

def reduce_core(g):
    m=sum(1<<v for v in g[0])
    while True:
        h=sum(1<<v for v in bits(m) if min(size(d[v]&m) for d in g)>=2
              and size((g[0][v]|g[1][v])&m)>=4)
        if h==m:return m
        m=h

def search(runs,mode):
    g=sweep(runs)[0] if mode else conflicts(runs)[0]
    m=reduce_core(g)
    v=sorted(bits(m),key=lambda i:(size((g[0][i]|g[1][i])&m),i),reverse=bool(mode))
    rows=[''.join(str((g[0][i]>>j&1)+2*(g[1][i]>>j&1)) for j in v) for i in v]
    t=subprocess.check_output([tmp/'core'],text=True,input=' '.join(map(str,[mode,len(v)]+rows)))
    print(t,flush=True)
    ans=dict(core=v,counts={},examples=[])
    for line in t.splitlines():
        if line.startswith('w '):
            ans['examples'].append(sorted(v[i] for i in bits(int(line.split()[1]))))
        else:
            k,n,c,f,z=line.split()
            ans['counts'][k]=dict(visits=int(n),eligible=int(c),fail=int(f),cpu=float(z))
    return ans

if __name__=='__main__':
    runs=frames()['M']
    d=[search(runs,i) for i in (0,1)]
    for k,r in d[0]['counts'].items():
        assert all(r[j]==d[1]['counts'][k][j] for j in ('eligible','fail'))
    v=d[0]['examples'][0]
    z=proj(runs,sum(1<<i for i in v))
    g,b,n=conflicts(z)
    assert g==limit(sweep(runs)[0],sum(1<<i for i in v))
    assert not any(simulate(z,dict(zip(v,ds)),2) for ds in itertools.product(range(4),repeat=len(v)))
    print(v)
    e=conflicts(runs)[1]
    cert=[[[i,j,*b[i,j][0]] for i,j in itertools.combinations(v,2) if (i,j) in b] for b in e]
    (out/'cores.json').write_text(json.dumps(dict(runs=d,signs=v,edges=cert),indent=1)+'\n')
