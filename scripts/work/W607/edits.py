from trial import src,rng,OUT
from audit import wire
from itertools import combinations
import json,time,subprocess
from collections import Counter

def solve(data):
    inp=[]
    for n,Y,fronts in data:
        inp.append(n)
        for y,f in zip(Y,fronts): inp.extend([len(f),*f,len(y),*y])
    lines=subprocess.check_output(['generated/work_W607/edits'],input=' '.join(map(str,inp)),text=True)
    return [list(map(int,l.split())) for l in lines.splitlines()]

def tiny():
    data=[]
    expected=[]
    for i in range(1,25):
        g=rng('edits',i)
        n=10
        Y=[g.choices(range(n),k=12) for _ in range(9)]
        F=[sorted(g.choices(range(7),k=g.randrange(1,6)),reverse=True) for _ in Y]
        data.append((n,Y,F))
        costs=Counter()
        for a in combinations(range(n),4):
            for b in combinations(set(range(n))-set(a),4):
                cost=0
                for y,f in zip(Y,F):
                    x=sum(u in a for u in y)
                    z=sum(u in b for u in y)
                    cost+=min(x+z-k-l for k in range(min(x+1,len(f))) for l in range(min(z,f[k])+1))
                costs[cost]+=1
        expected.append([min(costs),costs[min(costs)]])
    assert solve(data)==expected
    for i in range(1,25):
        g=rng('zero',i)
        labels=g.sample(range(12),12)
        Y=[g.choices(labels,k=20) for _ in range(9)]
        F=[[sum(r in labels[4:8] for r in y)]*(1+sum(r in labels[:4] for r in y)) for y in Y]
        assert solve([(12,Y,F)])[0][0]==0

def merge(f,h):
    z=[0]*(len(f)+len(h)-1)
    for i,a in enumerate(f):
        for j,b in enumerate(h): z[i+j]=max(z[i+j],a+b)
    return z

def union(*rows):
    z=[]
    for f in rows:
        if len(f)>len(z): z.extend([0]*(len(f)-len(z)))
        for i,b in enumerate(f): z[i]=max(z[i],b)
    return z

def split(s):
    # Minimum span of consecutive rare events, recorded by exact counts.
    p=[(i,c) for i,c in enumerate(s) if c in 'GÖ']
    need={(0,0):0}
    for l,(a,_) in enumerate(p):
        x=y=0
        for r in range(l,len(p)):
            b,c=p[r]
            if b-a>=135: break
            x+=c=='G';y+=c=='Ö'
            need[x,y]=min(need.get((x,y),136),b-a+1)
    both={}
    for (a,b),m in need.items():
        for (c,d),n in need.items():
            both[a+c,b+d]=min(both.get((a+c,b+d),271),m+n)
    # Independent sliding update around each rare position (earliest event as start).
    fs=[[0] for _ in range(136)]
    for i,c in enumerate(s):
        if c in 'GÖ':
            x=y=0
            for n,t in enumerate(s[i:i+135],1):
                x+=t=='G';y+=t=='Ö'
                fs[n]=union(fs[n],[y]*(x+1))
    for n in range(1,136): fs[n]=union(fs[n-1],fs[n])
    def direct(table,n):
        return union(*([y]*(x+1) for (x,y),m in table.items() if m<=n))
    for n in range(136): assert fs[n]==direct(need,n)
    out=[]
    for n in src.lens:
        env=union(*(merge(fs[k],fs[n-k]) for k in range(n+1)))
        assert env==direct(both,n)
        out.append(env)
    return out

if __name__=='__main__':
    tic=time.perf_counter()
    tiny()
    print('positive and tiny controls passed',flush=True)
    d=json.loads((OUT/'rare.json').read_text())
    F=d['fronts']
    result=solve([(83,wire()[1],F)])[0]
    print(result,flush=True)
    H=[union(*rows) for rows in zip(*(split(s) for s in dict(src.books())['FI']))]
    m4,m8=d['masses']
    passes=[]
    for k in range(11):
        h=[0]
        for j in range(9): h=merge(h,H[j] if k==9 or j==k else F[j])
        if k==10: assert h==d['pooled']
        passes.append(min(max(0,m4-i,m4-b,m8-i-b) for i,b in enumerate(h)))
    print(H,passes,time.perf_counter()-tic)
    (OUT/'edits.json').write_text(json.dumps(dict(minimum_ways=result,broken=H,deficits=passes)))
