import time,subprocess,json
from collections import Counter,defaultdict
from itertools import product
from guide import OUT,H,S,rng,load
from relax import possible
def run(cases):
    s=''.join(' '.join(map(str,[rev,len(v),len(w),*v,*w]))+'\n' for rev,v,w in cases)
    r=subprocess.run(['generated/work_W556/spacing'],input=s,text=True,capture_output=True,check=True)
    rows=[list(map(int,l.split())) for l in r.stdout.splitlines()]
    assert len(rows)==len(cases)
    return rows

def expand(w,mask):
    return w[0]+''.join(('?' if mask>>j&1 else '')+word for j,word in enumerate(w[1:]))
def grade(t,v):
    assert len(t)==len(v)
    by=defaultdict(Counter)
    for x,c in zip(v,t):
        if c!='?':by[x][c]+=1
    return sum(sum(hist.values())-max(hist.values()) for hist in by.values())

def brute(v,w):
    costs=Counter()
    for mask in range(1<<(len(w)-1)):
        t=expand(w,mask)
        for i in range(len(v)-len(t)+1):
            costs[grade(t,v[i:i+len(t)])]+=1
    assert sum(costs.values())==possible(w,len(v))
    best=min(costs)
    return [best,costs[best]]

def checks(d):
    cases=[]
    expected=[]
    for i in range(240):
        r=rng('loose',i)
        w=[''.join(r.choices('ABCDE',k=r.randrange(1,5))) for _ in range(r.randrange(1,9))]
        v=r.choices(range(10),k=sum(map(len,w))+r.randrange(7))
        ex=brute(v,w)
        for rev in range(2):
            cases.append((rev,v,w))
            expected.append(ex)
    for i in range(24):
        r=rng('loose-full',i)
        w=(H+' '+S if i%2 else S).split()
        # With no slack, only the unspaced rendering is possible.
        codes=[x for x in range(83) if x!=d['E1'][0]]
        r.shuffle(codes)
        v=[]
        for c in ''.join(w):
            j=ord(c)-65
            v.append(codes[j+26*(v[-1:]==[codes[j]])])
        for bad in range(2):
            q=v.copy()
            if bad:q[4]=q[0]
            assert all(x!=y for x,y in zip(q,q[1:]))
            for rev in range(2):
                cases.append((rev,q,w))
                expected.append([bad,1])
    assert [row[:2] for row in run(cases)]==expected

def main():
    start=time.monotonic()
    d=load()
    checks(d)
    v=[c+83*i for i,b in enumerate(d.values()) for c in b[1:]]
    rows=[]
    for t in (S,H+' '+S):
        w=t.split()
        best=[]
        for rev in range(2):
            row=run([(rev,v,w)])[0]
            cost,ties,nodes,a,b,mask=row
            if cost>=0:
                x=expand([s[::-1] for s in w[::-1]] if rev else w,mask)
                assert grade(x,(v[::-1] if rev else v)[a:b])==cost
                best.append(row[:2])
            rows.append([len(w),rev,possible(w,len(v)),row])
            print(rows[-1],time.monotonic()-start,flush=True)
        if len(best)==2:assert best[0]==best[1]
    (OUT/'spacing.json').write_text(json.dumps(dict(rows=rows,seconds=time.monotonic()-start))+'\n')
if __name__=='__main__':main()
