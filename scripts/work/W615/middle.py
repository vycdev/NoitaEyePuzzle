"""Generate K menu, compare tiny oracle, validate every full witness."""
import json,itertools as it,subprocess,time
from collections import Counter
import crib as c


def cases():
    for mask in range(32):
        mid=[w for i,w in enumerate(c.B[:5]) if mask>>i&1]
        z=mid+c.B[5:]
        s=''.join(z)
        for h,b in enumerate((s,s[::-1],''.join(z[::-1]))):
            t='WHATISABOVE'+''.join(v.lower() if f else v for v,f in c.flags(b))
            yield mask,h,t


def batch(jobs):
    data=''.join(' '.join(map(str,[len(x),len(y),s,*x,*y]))+'\n' for x,y,s in jobs)
    out=subprocess.check_output(['generated/work_W615/middle'],input=data,text=True,timeout=870)
    result=[]
    assert len(out.splitlines())==len(jobs)
    for (x,y,t),line in zip(jobs,out.splitlines()):
        n,*w=map(int,line.split())
        if n==2:
            assert len(w)==len(set(w))==len(t) and sorted(w)==w
            if y: assert w[10]<len(x)<=w[11]
            assert c.conflict(t,[(x+y)[i] for i in w])[0]==len(t)
        result.append((n,w))
    return result


def control():
    jobs=[]
    truth=[]
    for i in range(1,501):
        r=c.rng('middle',i)
        n=r.randrange(3,10) if i<=250 else r.randrange(12,17)
        t=''.join(r.choices('ABCDEFG',k=n))
        z=r.choices(range(7),k=n+r.randrange(4))
        cut=0 if i<=250 else r.randint(11,len(z)-n+11)
        jobs.append((z[:cut] if cut else z,z[cut:] if cut else [],t))
        grade=0
        for js in it.combinations(range(len(z)),n):
            if cut and not js[10]<cut<=js[11]: continue
            q=[z[j] for j in js]
            if c.code(t)==c.code(q): grade=2;break
            if all(len({v for w,v in zip(t,q) if w==a})==1 for a in set(t)): grade=1
        truth.append(grade)
    for mask,h,t in cases():
        z=c.code(t)
        for split in [False,True]:
            for broken in [False,True]:
                w=z[:]
                if broken: w[6]=81
                jobs.append((w[:11] if split else w,w[11:] if split else [],t))
                truth.append(0 if broken else 2)
    assert [n for n,_ in batch(jobs)]==truth
    return len(jobs)


if __name__=='__main__':
    start=time.monotonic()
    out=dict(controls=control(),results={})
    rows=dict(zip(c.NAMES,c.eyes()))
    for mask,h,t in cases():
        pairs=list(it.product(rows,repeat=2))
        jobs=[(rows[u],rows[v] if u!=v else [],t) for u,v in pairs]
        result=batch(jobs)
        count=Counter(n for n,_ in result)
        hits={u+v:w for (u,v),(n,w) in zip(pairs,result) if n==2}
        out['results'][str(mask)+'_'+str(h)]=dict(length=len(t),grades=''.join(str(n) for n,_ in result))
        if hits:
            if len(t)>out.get('best',0):
                out.update(best=len(t),ties={})
            if len(t)==out['best']: out['ties'][str(mask)+'_'+str(h)]=hits
            print(mask,h,len(t),count,flush=True)
        if time.monotonic()-start>900: raise TimeoutError
    out['seconds']=time.monotonic()-start
    (c.OUT/'middle.json').write_text(json.dumps(out,indent=1)+'\n')
