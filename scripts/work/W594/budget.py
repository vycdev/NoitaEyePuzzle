"""Twenty total errors imply at most one panel needing a curve past ten."""
import subprocess
from collections import Counter
from draws import *

def main():
    data=[]
    jobs=[]
    for i,c in enumerate(generate(samples.audit_books(),'development',False)):
        for p in running.PAIRS:
            wire=emit(c['plain'],(*p,c['key'][2]))
            if not samples.full(wire): continue
            prefix=[r[:25] for r in wire]
            ranks=running.ranks(prefix)
            for q in running.PAIRS:
                key=(*q,c['key'][2])
                x=audit.invert(prefix,key)
                assert [z[1:] for z in x]==[running.restore(r,q) for r in ranks]
                if hamming(x,[u[:25] for u in c['plain']])>20: continue
                jobs.append((i,p,key,wire,c['plain']))
                for u,w in zip(c['plain'],wire):
                    data.append(' '.join(map(str,[*q,len(u),*u,*w])))
    lines=iter(subprocess.check_output([BULK/'budget'],input='\n'.join(data),text=True).splitlines())
    records=[]
    for i,p,key,wire,plain in jobs:
        dp={(0,False):0}
        panels=[]
        for u,w in zip(plain,wire):
            n,m=map(int,next(lines).split())
            free=len(w)-26
            if max(n,m)>2000000:
                curve=[free]*11
            else:
                assert n==m
                curve=[]
                for k in range(21):
                    d,*v=map(int,next(lines).split())
                    if k<=10: curve.append(d)
                    if d<0: continue
                    assert k<=10 and v[:25]==w[:25] and v[-1]==w[-1]
                    assert Counter(zip(v,v[1:]))==Counter(zip(w,w[1:]))
                    assert hamming([v],[w])==d
                    x=audit.invert([v],key)
                    assert emit(x,key)==[v] and hamming(x,[u])==k
            panels.append([n,m,curve])
            step={}
            for (cost,high),dist in dp.items():
                for j,d in enumerate(curve+[free]):
                    if cost+j>20 or d<0 or (high and j>10): continue
                    z=cost+j,high or j>10
                    step[z]=max(step.get(z,-1),dist+d)
            dp=step
        bound=max(dp.values(),default=-1)
        loose=max(sum(len(w)-26 if j==k else max(0,max(s[2]))
                      for j,(w,s) in enumerate(zip(wire,panels))) for k in range(9))
        assert bound<=loose
        records.append(dict(case=i,p=p,q=key,panels=panels,bound=bound,loose=loose))
    cpu=float(next(lines).split()[1])
    print(cpu,len(records),max(r['bound'] for r in records),max(r['loose'] for r in records),
          sum(r['bound']>=199 for r in records))
    write(OUT/'budget.json',dict(cpu=cpu,records=records))

if __name__=='__main__':
    main()
