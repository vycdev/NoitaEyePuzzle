from itertools import combinations
import json
import sys
EXE="bounds" if "--bounds" in sys.argv else "right"
import subprocess
import time
from log import OUT, data, tags, rng, pattern
from skip import projection
from panelcheck import inputs


def run(jobs):
    buf=''.join(' '.join(map(str,[rev,strict,len(t),len(v),max(t)+1,*t,*v]))+'\n'
                for rev,strict,t,v in jobs)
    q=subprocess.run(['generated/work_W569/'+EXE],input=buf,text=True,capture_output=True,check=True)
    parsed=[[int(a),int(b),float(c)] for a,b,c in map(str.split,q.stdout.splitlines())]
    assert len(parsed)==len(jobs)
    return parsed


def tests(s):
    jobs=[]
    truth=[]
    for i in range(160):
        r=rng('singletons',i)
        n=r.randrange(4,13)
        v=r.choices(range(5),k=n)
        t=projection(r.choices(range(5),k=r.randrange(2,n+1)),5)
        for strict in (0,1):
            pairs=[(i,j) for i,j in combinations(range(len(t)),2) if strict or t[i]==t[j]]
            ok=any(all((v[p[i]]==v[p[j]])==(t[i]==t[j]) for i,j in pairs)
                   for p in combinations(range(n),len(t)))
            for rev in range(2):
                jobs.append((rev,strict,t,v))
                truth.append(ok)
    for i in range(24):
        r=rng('right-only',i)
        v=[]
        for x in s:
            v.extend(r.sample(range(42,65),r.randrange(7)))
            v.append(x)
        assert all(x!=y for x,y in zip(v,v[1:]))
        for rev in range(2):
            for strict in range(2):
                jobs.append((rev,strict,s,v))
                truth.append(True)
    for i,(a,b) in enumerate(zip(truth,run(jobs))):
        assert a==b[0],(i,a,b)


if __name__=='__main__':
    start=time.monotonic()
    t=tags(inputs()['right'])
    s=projection(t,len(set(t)))
    tests(s)
    v=sum([w[1:] for w in data()],[])
    out={}
    for strict in (0,1):
        a,b=run([(rev,strict,s,v) for rev in (0,1)])
        print(strict,a,b,flush=True)
        out[strict]=[a,b]
        out['seconds']=time.monotonic()-start
        (OUT/(EXE+'.json')).write_text(json.dumps(out,indent=2)+'\n')
        if a[0]!=1 or b[0]!=1:
            break
