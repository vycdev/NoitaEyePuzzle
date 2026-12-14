from depth import *

def compute(inst,base):
    v=sorted(set().union(*inst.cuts))
    g=inst.g
    rows=[''.join(str((g[0][i]>>j&1)+2*(g[1][i]>>j&1)) for j in v) for i in v]
    masks=sorted(''.join(str(int(j in c)) for j in v) for c in inst.cuts)
    extra=[]
    for i in range(len(base['events']['peak'])):
        extra.extend([int(i>=base['s']),''.join(str(int(base['route'][str(j)]==i)) for j in v)])
    lines=subprocess.check_output([tmp/'cells','lanes'],input=' '.join(map(str,[len(v),len(masks),*rows,*masks,len(extra)//2,*extra])),text=True).splitlines()
    cpu,visited=lines[0].split()
    lam,*w=map(float,lines[1].split())
    weights=dict(zip(v,w))
    primal=[]
    for r in lines[2:]:
        t,c,w,m=r.split()
        group=[j for j,x in zip(v,m) if x=='1']
        assert all(not(g[int(t)][i]>>j&1) for i,j in itertools.combinations(group,2))
        assert int(c)==max(len(set(group)&a) for a in inst.cuts)
        primal.append([int(t),int(c),float(w),group])
    assert all(sum(w for t,c,w,r in primal if j in r)>=.99999 for j in v)
    print(sum(weights.values())-30*lam,lam,len(primal),sum(w*c for t,c,w,r in primal),flush=True)
    return dict(cpu=float(cpu),enumerated=int(visited),dual=weights,lam=lam,basis=primal)

if __name__=='__main__':
    d={}
    base=json.loads((out/'packing.json').read_text())['body']['proofs'][-1]
    for name,r in frames().items():
        if name=='M':continue
        d[name]=compute(Instance(r),base)
        (out/'laneprices.json').write_text(json.dumps(d,indent=1)+'\n')
