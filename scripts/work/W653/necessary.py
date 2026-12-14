from local import *

def screen_all():
    runs=frames()['body']
    g,b,n=conflicts(runs)
    h,c=sweep(runs)
    assert h==g
    d={}
    for v in g[0]:
        m=((1<<83)-1)^(1<<v)
        subset=proj(runs,m)
        j=limit(g,m)
        l=limit(h,m)
        assert j==sweep(subset)[0]
        r=d[v]=f(j,8,8)
        if r['status']=='UNSAT':
            z=r['audit']=other(l,8,8)
            assert z['status']=='UNSAT'
        else:
            assert r['status']=='SAT'
            check(r,subset,8,8,conflicts(subset)[2])
        print(v,r['status'],flush=True)
    return d

if __name__=='__main__':
    f=Native('typed')
    other=Native('partition')
    start=time.perf_counter()
    d=screen_all()
    (out/'necessary.json').write_text(json.dumps(dict(tests=d,wall=time.perf_counter()-start),separators=(',',':'))+'\n')
    f.close()
    other.close()
