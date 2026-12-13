"""Generate and validate the finite word CSP. Run after compiling gap.cpp."""
import itertools as it,json,subprocess,time,resource
from pathlib import Path
from screen import pattern,sources,base,OUT,rng,NAMES

bulk=Path('generated/work_W637')
def groups(words,m):
    ans=[]
    for group in words:
        s=iter(pattern(group,m)[0])
        ans.extend([next(s) for _ in w] for w in group)
    return ans

def valid(t,rows,pos,g):
    labels={};left=set();outside=set();total=clean=0
    for i,(w,j) in enumerate(zip(t,pos)):
        assert j>=0 and j+len(w)<=len(rows[i//6])
        if i%6 and not 0<=j-pos[i-1]-len(t[i-1])<=g:return -1
        for c,v in zip(w,rows[i//6][j:]):
            if labels.setdefault(v,c)!=c:return -1
            if i<6:
                left.add(v)
                if i!=2:outside.add(v)
            else:
                total+=v in left
                clean+=i!=6 and v in outside
    if total<4 or clean<2:return 0
    return 1+int(rows[0][pos[2]:pos[2]+4]==rows[1][pos[6]:pos[6]+4])

def tiny(t,y):
    def starts(u):
        return [[a+b for a,b in zip(it.accumulate([0]+list(map(len,u))),ds)]
                for ds in it.combinations_with_replacement(range(3),6)]
    vals=[129]*3
    for a,b in it.product(starts(t[:6]),starts(t[6:])):
        p=a+b
        g=max(p[i]-p[i-1]-len(t[i-1]) for i in range(12) if i%6)
        k=valid(t,y,p,g)
        for h in range(k+1):vals[h]=min(vals[h],g)
    return vals

def controls(t,m):
    for i in range(1,25):
        r=rng('gaps'+str(m),i)
        symbols=r.sample(range(83),83)
        names=dict(zip(dict.fromkeys(sum(t,[])),symbols))
        y=[[],[]]
        for j,w in enumerate(t):
            row=y[j//6]
            row.extend(r.sample(symbols[-20:],r.randrange(3)))
            row.extend(names[c] for c in w)
        yield i,t,y
        bad=[s[:] for s in y]
        bad[0]=[0]*len(bad[0])
        yield 24+i,t,bad
        small=[w[:4 if j in (2,6) else 2] for j,w in enumerate(t)]
        z=[[names[c] for w in small[j:j+6] for c in w] for j in (0,6)]
        for row in z:
            for _ in range(2):row.insert(r.randrange(len(row)+1),r.randrange(25))
        yield i+48,small,z

def generate():
    x=base.eyes();words=sources()[1]
    cases={}
    for m in range(2):
        t=groups(words,m)
        for n,u,y in controls(t,m):cases[n,m,0,1]=u,y
        for p,q in it.permutations(range(9),2):cases[0,m,p,q]=t,[x[p],x[q]]
    return cases

def run():
    start=time.monotonic()
    cases=generate()
    with (bulk/'in').open('w') as f:
        for key,(t,y) in cases.items():
            print(*key,file=f)
            codes={}
            for w in t:print(len(w),*(codes.setdefault(c,len(codes)) for c in w),file=f)
            for row in y:print(len(row),*row,file=f)
    def limit():resource.setrlimit(resource.RLIMIT_CPU,(600,600))
    with (bulk/'in').open() as f,(bulk/'out').open('w') as o:
        subprocess.run([bulk/'gap'],stdin=f,stdout=o,check=True,preexec_fn=limit)
    records={};nodes=0
    for line in (bulk/'out').read_text().splitlines():
        task,m,p,q,h,g,n,ok,*pos=map(int,line.split())
        key=task,m,p,q
        nodes+=n
        t,y=cases[key]
        if ok:assert valid(t,y,pos,g)>=h
        records.setdefault(key,{}).setdefault(h,{})[g]=pos
    assert records.keys()==cases.keys()
    result=[]
    for key,by in records.items():
        task,m,p,q=key
        best=[min((g for g,v in by[h].items() if v),default=129) for h in range(3)]
        assert best==sorted(best)
        for h,d in by.items():
            assert all((g in d) for g in [0,1,2,4,8,128])
            assert all(bool(pos)==(g>=best[h]) for g,pos in d.items())
            assert best[h]==0 or best[h]-1 in d
        if not task:
            result.append([m,p,q,best,[by[h].get(g) for h,g in enumerate(best)]])
        elif task<=24:assert best[2]<=2
        elif task<=48:assert best==[129]*3
        else:assert tiny(*cases[key])==best
    receipt=dict(nodes=nodes,results=result,seconds=time.monotonic()-start)
    (OUT/'gap.json').write_text(json.dumps(receipt)+'\n')
    for m,h in it.product(range(2),range(3)):
        v=[b[h] for mode,p,q,b,z in result if m==mode]
        print(m,h,min(v),[sum(k<=g for k in v) for g in [0,1,2,4,8,128]])
    print(nodes,receipt['seconds'])
if __name__=='__main__':run()
