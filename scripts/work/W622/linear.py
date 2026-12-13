import itertools,json
from common import OUT,LENGTHS,rng,data,wire
from main import invoke

def oracle(s,p):
    hist=[0]*20
    for a,b,c in itertools.product(range(p),repeat=3):
        g=[(a*x*x+b*x+c)%p for x in range(p)]
        if 0 in g:continue
        hits=0
        legal=False
        for d,e,f,k in itertools.product(range(p),repeat=4):
            v=[(d+e*x+f*x*x+k*x**3)%p for x in range(p)]
            ends=set()
            for row in s:
                h=0
                for x in row:h=(g[x]*h+v[x])%p
                ends.add(h)
                if len(ends)>1:break
            if len(ends)==1:
                hits+=1
                legal|=bool(e or f or k or (d and a))
        i=[p**j for j in range(5)].index(hits)+5*bool(a)
        hist[i]+=1
        hist[i+10]+=legal
    return hist

def plant(i):
    r=rng('G',i)
    a=r.randrange(1,83)
    z=r.randrange(83)
    t=r.choice(sorted(set(range(83))-{j*j%83 for j in range(83)}))
    co=[r.randrange(83) for _ in range(3)]+[r.randrange(1,83)]
    g=[a*((x-z)**2-t)%83 if i%2 else a for x in range(83)]
    v=[sum(d*x**j for j,d in enumerate(co))%83 for x in range(83)]
    y=r.randrange(83)
    s=[]
    for n in LENGTHS:
        while True:
            h=0
            row=[]
            while len(row)<n-2:
                x=r.randrange(83)
                if x!=(row[-1] if row else 66):
                    row.append(x)
                    h=(g[x]*h+v[x])%83
            ok=[x for x in range(83) if x!=row[-1] and (g[x]*h+v[x])%83==y]
            if ok:break
        row.append(ok[0])
        s.append(row)
    return s

def run(jobs):
    rows,t=invoke('linear',''.join(str(p)+'\n'+wire(s) for p,s in jobs))
    assert len(rows)==len(jobs)*2 and rows[::2]==rows[1::2]
    for (p,s),v in zip(jobs,rows[::2]):
        assert sum(v[:5])==p-1 and sum(v[5:10])==(p-1)**2*p//2
    return rows[::2],t

if __name__=='__main__':
    small=[]
    for i in range(12):
        r=rng('Gtiny',i)
        s=[[r.randrange(5) for j in range(k+1)] for k in range(9)]
        s=[s[j%(i%9+1)] for j in range(9)]
        small.append((5,s))
    a,t=run(small)
    assert a==[oracle(s,p) for p,s in small]
    plants,u=run([(83,plant(i)) for i in range(4)])
    assert all(sum(v[10+i%2*5:15+i%2*5]) for i,v in enumerate(plants))
    s=[v[1:] for v in data()]
    result,w=run([(83,s),(83,[v[::-1] for v in s])])
    receipt=dict(tiny=a,plants=plants,eyes=result,kernel_seconds=[t,u,w])
    (OUT/'linear.json').write_text(json.dumps(receipt,indent=1)+'\n')
    print(result,t,u,w)
