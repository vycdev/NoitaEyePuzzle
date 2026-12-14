"""Generate charts, verify sparse menu coverage and retain compact histograms."""
import subprocess
from collections import defaultdict, Counter
from math import gcd,comb
from shared import *

def shapes():
    classes=defaultdict(list)
    for law,X in LAWS.items():
        for u in range(1,82):
            if gcd(82,u)!=1: continue
            key=min(tuple(sorted(u*(x-y)%82 for x in X)) for y in X)
            classes[key].append((law,u))
    return list(classes.items())

def encode_job(m,X,Y,f):
    return ' '.join(map(str,[m,len(Y[0]),len(Y),f,len(X),*X]+[z for row in Y for z in [len(row),*row]]))

def checked_jobs():
    for tag,Y in eyes().items():
        f=next(t for t,x in enumerate(zip(*Y)) if len(set(x))>1)
        for group,rows in [('packet',[Y[4]]+Y[:4]+Y[5:]),('pair',[Y[6][:64],Y[0][:64]])]:
            for i,(shape,names) in enumerate(shapes()):
                yield (tag,group,i), (82,shape,rows,f)

def enumerate_lags(L,m):
    yield (0,0,0,0)
    for i in range(1,L+1):
        for a in range(1,m):
            yield (i,a,0,0)
            for j in range(i+1,L+1):
                for b in range(1,m):
                    yield (i,a,j,b)

def oracle(m,X,rows,f):
    H=len(rows[0])
    count=Counter()
    primary=Counter()
    good=[]
    for i,a,j,b in enumerate_lags(H-1-f,m):
        # Exhaustive without lag-based skips. Explicit common translation.
        diff=[]
        for row in rows:
            vals=[]
            for t,y in enumerate(row):
                z=y-rows[0][t]
                if i and t>=i: z-=a*vals[t-i]
                if j and t>=j: z-=b*vals[t-j]
                vals.append(z%m)
            diff.append(vals)
        stop=next((t for t in range(H) if not any(all((seq[t]+x)%m in X for seq in diff if t<len(seq)) for x in X)),H)
        count[stop]+=1
        if 0<i<=2 and j<=2: primary[stop]+=1
        if stop==H: good.append([i,a,j,b])
    return dict(count),dict(primary),sorted(good)

def synthetic():
    rng=random.Random(733)
    jobs=[]
    for m in (3,4,5,6):
        for f in (0,1,2):
            for k in range(5):
                X=rng.sample(range(m),1+rng.randrange(m))
                C=[rng.randrange(m) for _ in range(f)]
                rows=[C+[rng.randrange(m) for _ in range(n-f)] for n in (10,7,9)]
                jobs.append((m,X,rows,f))
    for law,X in LAWS.items():
        rows=[]
        for n in (78,64,72):
            x=[rng.choice(X) for _ in range(n)]
            rows.append([(w+(41*x[t-11] if t>=11 else 0)+(80*x[t-47] if t>=47 else 0)+t*t)%82
                         for t,w in enumerate(x)])
        jobs.append((82,X,rows,0))
    return jobs

def timed_children():
    r=resource.getrusage(resource.RUSAGE_CHILDREN)
    return r.ru_utime+r.ru_stime

def run(jobs):
    raw='\n'.join(encode_job(*q) for q in jobs)+'\n'
    joined=[]
    cpu=[]
    for alg in ('A','B'):
        prev=timed_children()
        resp=subprocess.run([TMP/'delays',alg],text=True,input=raw,capture_output=True,check=True)
        cpu.append(round(timed_children()-prev,5))
        batch=[]
        for (m,X,Y,f),line in zip(jobs,resp.stdout.splitlines(),strict=True):
            H=len(Y[0])
            L=H-1-f
            nums=list(map(int,line.split()))
            stop,prim=[{i:x for i,x in enumerate(nums[j:j+H+1]) if x} for j in (0,H+1)]
            values=nums[2*H+2:]
            assert len(values)==2+4*values[1] and stop.get(H,0)==values[1]
            assert sum(stop.values())==1+(m-1)*L+(m-1)**2*comb(L,2)
            assert sum(prim.values())==m*m-1
            batch.append((stop,prim,[values[k:k+4] for k in range(2,len(values),4)]))
        if joined: assert joined==batch
        joined=batch
    return joined,cpu

if __name__=='__main__':
    start=limit()
    controls=synthetic()
    out,tc=run(controls)
    for q,r in zip(controls,out):
        if q[0]==82: assert [11,41,47,80] in r[2]
        else: assert oracle(*q)==r
    jobs=dict(checked_jobs())
    classes=shapes()
    print('cases',len(jobs),'shapes',len(classes),flush=True)
    res,t=run(list(jobs.values()))
    info=json.loads((OUT/'A.json').read_text())
    summary={}
    totals=Counter()
    leads={}
    shared=0
    for (tag,scope,i),(stop,prim,good) in zip(jobs,res):
        m,X,Y,f=jobs[tag,scope,i]
        for law,u in classes[i][1]:
            if u!=1: continue
            shared+=1
            ref=info['cells'][tag+'-'+law]['pair_first' if scope=='pair' else 'nine_first']
            assert {int(k):v for k,v in ref.items()}==prim
        name=tag+'-'+scope+'-'+str(i)
        summary[name]=stop
        totals[scope]+=sum(stop.values())
        totals[scope+'_nominal']+=sum(stop.values())*len(classes[i][1])
        totals[scope+'_pass']+=len(good)
        if good: leads[name]=good
    assert shared==96
    print(t,totals,len(leads),shared)
    save('delays',dict(shapes=classes,child_cpu_s=t,controls_cpu_s=tc,tiny=60,plants=4,shared=shared,
                       totals=totals,first_fail=summary,passing=leads),start)
