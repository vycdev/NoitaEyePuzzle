"""Find inclusion-minimal obstructions with positive one-group releases."""
import json
import subprocess
import time
from itertools import combinations
from collections import Counter
from log import OUT, data, rng, tags
from panelcheck import inputs


def run(jobs,replay=False,timeout=None):
    exe='core' if replay else 'bounds'
    buf=''.join(('' if replay else '2 0 ')+' '.join(map(str,[len(t),len(v),max(t)+1,*t,*v]))+'\n'
                for t,v in jobs)
    q=subprocess.run(['generated/work_W569/'+exe],input=buf,text=True,capture_output=True,check=True,timeout=timeout)
    parsed=[]
    for l,(t,v) in zip(q.stdout.splitlines(),jobs):
        a,b,c,*indices=l.split()
        xy=list(map(int,indices))
        if a=='1' and not replay:
            assert len(xy)==len(t) and xy==sorted(set(xy)) and xy[0]>=0 and xy[-1]<len(v)
            assert all(v[xy[i]]==v[xy[j]] for i,j in combinations(range(len(t)),2) if t[i]>=0 and t[i]==t[j])
        parsed.append([int(a),int(b),float(c),xy])
    assert len(parsed)==len(jobs)
    return parsed


def tiny():
    jobs=[]
    truth=[]
    for i in range(240):
        r=rng('release',i)
        n=r.randrange(4,13)
        v=r.choices(range(6),k=n)
        x=r.choices(range(4),k=r.randrange(2,n+1))
        active=sorted(set(x))[:r.randrange(1,5)]
        t=[active.index(c) if c in active else -1 for c in x]
        pairs=[(i,j) for i,j in combinations(range(len(t)),2) if t[i]>=0 and t[i]==t[j]]
        truth.append(int(any(all(v[p[i]]==v[p[j]] for i,j in pairs) for p in combinations(range(n),len(t)))))
        jobs.append((t,v))
    for reverse in [False,True]:
        assert [x[0] for x in run(jobs,reverse)]==truth


def shrink(v,s,n):
    start=time.monotonic()
    keys=[x for x,c in Counter(s).most_common(n) if c>1]
    pool=keys.copy()
    releases={}
    log=[]
    for x in keys[::-1]:
        if time.monotonic()-start>900:
            break
        rem=[y for y in pool if y!=x]
        t=[rem.index(c) if c in rem else -1 for c in s]
        a,=run([(t,v)])
        log.append([x,*a[:3]])
        print(x,a[:3],flush=True)
        if a[0]==0:
            pool=rem
        if a[0]==1:
            releases[x]=a[3]
    for x,seq in releases.items():
        assert all(len({v[j] for c,j in zip(s,seq) if c==y})==1 for y in pool if y!=x)
    ref=[pool.index(c) if c in pool else -1 for c in s]
    ans,=run([(ref,v)],True)
    print('replay',ans,flush=True)
    assert ans[0]!=1
    return dict(trials=log,minimal=len(releases)==len(pool),projection=ref,retained=pool,
                witnesses=[releases.get(x) for x in pool],replay=ans,seconds=time.monotonic()-start)


if __name__=='__main__':
    tiny()
    v=sum([w[1:] for w in data()],[])
    out={}
    for name,n in [('full',3),('short',6),('right',23)]:
        out[name]=shrink(v,tags(inputs()[name]),n)
        (OUT/'core.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
