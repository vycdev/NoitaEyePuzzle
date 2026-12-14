"""Continue the common-split test above d=5."""
from groups import scan,core,eyes,splits,perf_counter,save,summarize,verify,digest


def solve(depth,high,targets,full):
    start=perf_counter()
    f=core.frame(eyes(),3)
    parts=splits(9,depth,depth)
    stats,z=scan(83,f,depth,depth,high)
    d=dict(stats=stats,depth=depth,max_size=high,scan_seconds=round(perf_counter()-start,6))
    print(d,flush=True)
    name='shared_'+str(depth)
    save(name,d)
    if stats['capped']:
        return
    assert set(parts)==set(z)
    if full:
        data,certs=summarize(z,parts,depth,targets)
        data['bounds_digest']=digest([certs[k][0] for k in sorted(certs)])
        d['summary']=data
    else:
        certs={k:(0,None) for k in parts}
    save(name,d)
    for q in targets:
        order=sorted((k for k,(b,y) in certs.items() if b<=q),
                     key=lambda k:(certs[k][0],-len(z[k]),k))
        if order:
            d[str(q)]=verify(f,parts,z,q,order)
            print(depth,q,d[str(q)],flush=True)
            save(name,d)
    d['seconds']=round(perf_counter()-start,6)
    save(name,d)


if __name__=='__main__':
    solve(6,57,[27,30,37],True)
