"""Cross-check relaxed spacing minima with W556 panel DP."""
import json
import subprocess
import time
from itertools import product
from log import OUT, data, cases, rng
from math import comb


def run(rows, exe='panels'):
    buf=''.join(' '.join(map(str,[cap,'_'.join(ws),len(d),*(x for b in d for x in [len(b),*b])]))+'\n'
                for cap,ws,d in rows)
    res=subprocess.run(['generated/work_W569/'+exe],input=buf,text=True,check=True,capture_output=True)
    parsed=[list(map(int,l.split())) for l in res.stdout.splitlines()]
    assert len(parsed)==len(rows)
    return parsed


def brute(d,ws):
    v=[(i,x) for i,w in enumerate(d) for x in w]
    best=10000
    ties=0
    for sep in product(['','?'],repeat=len(ws)-1):
        s=ws[0]+''.join(g+w for g,w in zip(sep,ws[1:]))
        for p in range(len(v)-len(s)+1):
            pairs=list(zip(v[p:p+len(s)],s))
            loss=0
            for z in set(v[p:p+len(s)]):
                cs=[c for a,c in pairs if a==z and c!='?']
                if cs:
                    loss+=len(cs)-max(map(cs.count,cs))
            if loss<best:
                best,ties=loss,0
            ties+=int(loss==best)
    return [best,ties]


def tests(exe):
    rows=[]
    expected=[]
    for i in range(240):
        r=rng('breaks',i)
        ws=[''.join(r.choices('ABCD',k=r.randrange(1,5))) for _ in range(r.randrange(2,9))]
        n=sum(map(len,ws))+r.randrange(7)
        k=r.choice([1,2,3]) if n>=3 else 1
        # Ensure at most two physical seams for the independent implementation.
        bounds=[0]+sorted(r.sample(range(1,n),k-1))+[n]
        d=[r.choices(range(6),k=b-a) for a,b in zip(bounds,bounds[1:])]
        ans=brute(d,ws)
        rows.append((ans[0],ws,d))
        expected.append(ans)
    for i in range(24):
        r=rng('alias',i)
        a,b=cases()[['short','full'][i%2]]
        ws=a+b
        abc=r.sample([x for x in range(83) if x!=66],52)
        v=[]
        for c in ''.join(ws):
            j=ord(c)-65
            v.append(abc[j+26*int(v[-1:]==[abc[j]])])
        cut=10+i*4
        for bad in range(2):
            z=v.copy()
            if bad:
                z[4]=z[0]
            assert all(x!=y for x,y in zip(z,z[1:]))
            rows.append((bad,ws,[z[:cut],z[cut:]]))
            expected.append([bad,1])
    for i,(job,ans,res) in enumerate(zip(rows,expected,run(rows,exe))):
        assert res[:2]==ans,(i,job,ans,res)


def inputs():
    t=cases()
    return {'right':t['short'][1],**{k:a+b for k,(a,b) in t.items()}}


def count(d,ws):
    l=sum(map(len,ws))
    m=len(ws)-1
    return sum(comb(m,k)*max(0,sum(map(len,d))-l-k+1) for k in range(m+1))


if __name__=='__main__':
    tests('panels')
    d=[x[1:] for x in data()]
    out={}
    for name,ws in inputs().items():
        cap=json.loads((OUT/'edges.json').read_text())[name]['best']
        start=time.monotonic()
        row,=run([(cap,ws,d)])
        out[name]=dict(budget=cap,answer=row,seconds=time.monotonic()-start,menu=count(d,ws))
        print(name,out[name],flush=True)
        (OUT/'panels.json').write_text(json.dumps(out,indent=2)+'\n')
