from depth import *

def search(f,a,s,q,cost,audit=False,cap=599):
    graph=a.h if audit else a.g
    rows=sorted(''.join(str(int(v in c)) for v in sorted(graph[0])) for c in (a.alt if audit else a.cuts))
    z=f(graph,s,q,cap,(cost,int(audit),len(rows),*rows))
    z.update(s=s,q=q,below=cost)
    if z['status']=='SAT':
        check(z,a.runs,s,q,a.n)
        z['cost']=sum(max(1,c) for c in z['events']['peak'])+s+q-len(z['events']['peak'])
        assert z['cost']<cost
    return z

def tiny(f):
    count=0
    for i in range(64):
        r=random.Random(int.from_bytes(hashlib.sha256(f'W653|charge|{i}'.encode()).digest(),'big'))
        z=[(j,0,[r.randrange(5) for _ in range(r.randint(5,15))]) for j in range(2)]
        a=Instance(z)
        v=sorted(a.g[0])
        for k in range(1,5):
            for s in range(k+1):
                best=99
                for ds in itertools.product(range(k),repeat=len(v)):
                    y=simulate(z,dict(zip(v,ds)),s)
                    if y:best=min(best,k+sum(max(0,c-1) for c in y['peak']))
                for audit in (True,False):
                    w=search(f,a,s,k-s,99,audit)
                    assert w.get('cost',99)==best
                    assert search(f,a,s,k-s,best,audit)['status']=='UNSAT'
                count+=1
    return count

def compute(f,name,runs,base,audit,cap):
    a=Instance(runs)
    k=min(map(sum,base['minimal']))
    splits=[v for v in base['minimal'] if sum(v)==k]
    d=dict(tests=[])
    if audit:
        best=json.loads((out/'charge.json').read_text())[name]['best']
    else:
        z=json.loads((out/'depth.json').read_text())[name]['tests']
        best=min(sum(v['events']['peak']) for j,v in {**base['steps'],**z}.items()
                 if sum(map(int,j.split(',')[:2]))==k and v['status']=='SAT')
    print(name,'start',best,flush=True)
    for s,q in sorted(splits,key=lambda z:-z[0]):
        w=search(f,a,s,q,best,audit,cap)
        d['tests'].append(w)
        if 'cost' in w:
            assert not audit
            assert min(w['events']['peak'])>0
            best=w['cost']
        print(name,s,q,w['status'],best,w['cpu'],flush=True)
    d['best']=best
    return d

if __name__=='__main__':
    f=Native('charge')
    d=dict(controls=tiny(f))
    print(d,flush=True)
    audit=sys.argv[1]=='audit'
    base=json.loads((out/'typed.json').read_text())
    for name,r in reversed(list(frames().items())):
        d[name]=compute(f,name,r,base[name],audit,float(sys.argv[2]) if len(sys.argv)>2 else 599)
        if len(sys.argv)<3:
            (out/('charge_audit.json' if audit else 'charge.json')).write_text(json.dumps(d,indent=1)+'\n')
    f.close()
