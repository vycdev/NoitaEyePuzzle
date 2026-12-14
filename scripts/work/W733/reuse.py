"""How many panels could use an aligned stream? Enumerate potential reuse edges."""
from itertools import combinations
from collections import Counter
import delays as D
from shared import *

def replay(q,setting):
    m,X,(r,z),f=q
    i,a,j,b=setting
    p=[]
    for t,(x,y) in enumerate(zip(r,z)):
        c=x-y-(a*p[t-i] if i and i<=t else 0)-(b*p[t-j] if j and j<=t else 0)
        p.append(c%m)
    return all(any((d+x)%m in X for x in X) for d in p)

def plants():
    rng=random.Random(733)
    tests=[]
    keys=[]
    for k,(law,chart) in enumerate(LAWS.items()):
        for f in (2,9,20,24):
            u=rng.choice([z for z in range(82) if z%2 and z!=41])
            X=[(x*u)%82 for x in chart]
            H=98+k
            L=H-1-f
            left=[rng.choice(X) for _ in range(H+9)]
            right=left[:f]+[rng.choice([x for x in X if x!=left[f]])]
            right.extend(rng.choice(X) for _ in range(H-1-f))
            digits=[rng.randrange(82) for _ in left]
            rows=[[(v+(2*r[t-7] if t>=7 else 0)+(41*r[t-L] if t>=L else 0)+digits[t])%82 for t,v in enumerate(r)] for r in (left,right)]
            tests.append((82,X,[r[:H] for r in rows],f))
            keys.append([7,2,L,41])
    out,cpu=D.run(tests)
    for q,r,key in zip(tests,out,keys):
        assert key in r[2] and replay(q,key)
    return dict(count=len(out),cpu=cpu)

def main():
    start=limit()
    info=dict(plants=plants(),per_pair={})
    data=eyes()
    charts=D.shapes()
    totals=Counter()
    cpus=[0.,0.]
    for i,j in combinations(range(9),2):
        if max(cpus)+time.process_time()>1440: break
        pair=w21.SHORT[i]+'-'+w21.SHORT[j]
        jobs=[]
        for tag,Y in data.items():
            f=next(t for t,(x,y) in enumerate(zip(Y[i],Y[j])) if x!=y)
            H=min(len(Y[i]),len(Y[j]))
            assert H-1-f>=2
            jobs.extend((82,X,[Y[i][:H],Y[j][:H]],f) for X,names in charts)
        result,cpu=D.run(jobs)
        cpus=[a+b for a,b in zip(cpus,cpu)]
        packet={}
        for h,tag in enumerate(data):
            group=range(60*h,60*h+60)
            n=len(jobs[60*h][2][0])
            f=jobs[60*h][3]
            hist=Counter()
            base=Counter()
            passing=[]
            for l in group:
                sel,pri,good=result[l]
                names=charts[l%60][1]
                hist.update(sel)
                totals['nominal']+=len(names)*sum(sel.values())
                if any(step==1 for name,step in names):
                    base.update(pri)
                if good:
                    assert all(replay(jobs[l],s) for s in good)
                    passing.append([l%60,good])
            assert sum(base.values())==4*6723
            totals.update(settings=sum(hist.values()),supported=hist[n],original=sum(base.values()),
                         original_supported=base[n])
            raw=json.dumps(result[60*h:60*h+60],sort_keys=True).encode()
            packet[tag]=dict(n=n,f=f,support=hist[n],base=base[n],longest=max(hist),
                             longest_original=max(base),passing=passing,digest=sha(raw))
        info['per_pair'][pair]=packet
        print(pair,totals['supported'],cpus,flush=True)
    info.update(cpu_children=cpus,totals=totals,complete=len(info['per_pair'])==36)
    assert max(cpus)+time.process_time()<1500
    save('reuse',info,start)

if __name__=='__main__':main()
