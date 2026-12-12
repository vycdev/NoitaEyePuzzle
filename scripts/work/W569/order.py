from itertools import permutations, combinations
import json
EXE='order'
import subprocess
import time
from log import OUT, data, rng, tags, legal, L
from skip import projection, native, backward
from panelcheck import inputs


def run(jobs):
    buf=''.join(' '.join(map(str,[rev,len(t),max(t)+1,len(d),*t,
                                    *(x for w in d for x in [len(w),*w])]))+'\n' for rev,t,d in jobs)
    q=subprocess.run(['generated/work_W569/'+EXE],input=buf,text=True,capture_output=True,check=True)
    parsed=[[int(a),int(b),float(c)] for a,b,c in map(str.split,q.stdout.splitlines())]
    assert len(parsed)==len(jobs)
    return parsed


def tests():
    jobs=[]
    truth=[]
    for i in range(160):
        r=rng('order-tiny',i)
        n=r.randrange(4,12)
        x=r.choices(range(5),k=n)
        t=projection(r.choices(range(4),k=r.randrange(2,n+1)),r.randrange(1,5))
        s=[0]+sorted(r.sample(range(1,n),r.randrange(1,4)))+[n]
        d=[x[p:q] for p,q in zip(s,s[1:])]
        pairs=[(i,j) for i,j in combinations(range(len(t)),2) if t[i]>=0 and t[i]==t[j]]
        ok=any(all(v[p[i]]==v[p[j]] for i,j in pairs) for seq in permutations(d)
               for v in [sum(seq,[])] for p in combinations(range(n),len(t)))
        for rev in range(2):
            jobs.append((rev,t,d))
            truth.append(ok)
    for i in range(24):
        r=rng('order-wide',i)
        t=tags(inputs()[['short','full'][i%2]])
        rev=i//2%2
        order=r.sample(range(9),9)
        loc=[(j,k) for j in order for k in range(1,L[j])]
        pts=sorted(r.sample(range(1018),len(t)))
        # Embed on the full frame. Rank names chosen only for these injections.
        labels=[x for x in range(83) if x!=66][::1-2*rev]
        while True:
            d=[[66]+[None]*(l-1) for l in L]
            for j,h in zip(pts,projection(t,len(set(t)))):
                a,b=loc[j]
                d[a][b]=labels[h]
            for w in d:
                for k in range(1,len(w)):
                    if w[k] is None:
                        while w[k] is None or w[k]==w[k-1] or w[k] in w[k+1:k+2]:
                            w[k]=r.randrange(83)
            if legal(d,66):
                break
        jobs.append((rev,projection(t,10),[w[1:] for w in d]))
        truth.append(True)
    for i,(a,b) in enumerate(zip(truth,run(jobs))):
        assert a==b[0],(i,a,b)


if __name__=='__main__':
    start=time.monotonic()
    tests()
    d=[w[1:] for w in data()]
    out={'right':[]}
    v=sum(d,[])
    for h in range(7,13):
        t=projection(tags(inputs()['right']),h)
        a,b=native([(t,v),(t[::-1],v[::-1])])
        c=backward(t,v)
        assert a[0]==b[0]==c[0]==1
        out['right'].append([h,a,b,c])
    for name in ['full','short']:
        s=tags(inputs()[name])
        out[name]=[]
        for h in range(1,11):
            t=projection(s,h)
            a,b=run([(rev,t,d) for rev in range(2)])
            print(name,h,a,b,flush=True)
            out[name].append([h,a,b])
            out['seconds']=time.monotonic()-start
            (OUT/'order.json').write_text(json.dumps(out,indent=2)+'\n')
            if a[0]!=1 or b[0]!=1:
                break
