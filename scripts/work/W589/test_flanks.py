"""Run from root with python3 -B scripts/work/W589/test_flanks.py [eye]."""
import sys, random, json, time, hashlib
from pathlib import Path
from collections import defaultdict, Counter
from itertools import combinations

sys.path.insert(0,'scripts')
import corpus
from work.W536.screen import load, NAMES

OUT=Path('results/work/W589')
K=range(83)

def rng(arm,i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W589|{arm}|{i}'.encode()).digest(),'big'))

def inputs():
    x,holes,v=load()
    for short,m in zip(NAMES,x):
        item=corpus.load()[('east' if short[0]=='E' else 'west')+short[1]]
        rows=item['rows']
        assert corpus.triangles(rows)==item['trigrams']
        # Direct slices, independent of coordinate table.
        d=[]
        for u,w in zip(rows[::2],rows[1::2]):
            for j in range(0,len(u),3):
                d.append(25*u[j]+5*u[j+1]+w[j])
                if j+2<len(w):
                    d.append(25*w[j+2]+5*w[j+1]+u[j+2])
        assert d==item['values'] and d[1:]==[v[a] for a in m] and d[1]==66
        assert legal(m)
    free=[sorted(set(range(len(m)))-h) for m,h in zip(x,holes)]
    edges=[[i for i in f if i+1 in f] for f in free]
    counts=Counter(m[i] for m,f in zip(x,free) for i in f)
    bins=[[a for a in K if a!=66 and lo<=counts[a]<hi] for lo,hi in [(0,1),(1,4),(4,7),(7,2000)]]
    return x,free,edges,bins

def legal(m):
    return all(a!=b for a,b in zip(m,m[1:]))

def draw(x,free,r):
    y=[]
    for m,f in zip(x,free):
        z=m.copy()
        q=[m[i] for i in f]
        while True:
            r.shuffle(q)
            for i,a in zip(f,q): z[i]=a
            if legal(z): break
        y.append(z)
    return y

def perm(bins,r):
    h=list(K)
    for g in bins:
        t=g.copy()
        r.shuffle(t)
        for i,j in zip(g,t): h[i]=j
    return h

def swap_options(y,free,blocked,p,i):
    m=y[p]
    choices=defaultdict(list)
    for j in free[p]:
        if (p,j) in blocked or m[i]==m[j]: continue
        m[i],m[j]=m[j],m[i]
        if all(m[h]!=m[k] for h in (i,j) for k in (h-1,h+1) if k<len(m)):
            choices[m[i]].append(j)
        m[i],m[j]=m[j],m[i]
    return choices

def plant(base,free,edges,r,n=16):
    for restart in range(101):
        y=[m.copy() for m in base]
        locked=set()
        records=[]
        seen=set()
        for step in range(n):
            pools=[]
            for side in range(2):
                anchors=defaultdict(list)
                for k in range(side,9,2):
                    for i in edges[k]:
                        if (k,i) not in locked and (k,i+1) not in locked:
                            anchors[y[k][i+side]].append((k,i+1-side))
                pools.append([(a,u,v) for a,g in anchors.items() for u,v in combinations(g,2)])
            if not all(pools): break
            for trial in range(500):
                p,u,v=r.choice(pools[0])
                s,w,z=r.choice(pools[1])
                if p==s: continue
                loc=[u,v,w,z]
                new=set(loc)|{(k,i+(-1 if j<2 else 1)) for j,(k,i) in enumerate(loc)}
                if len(new)!=8: continue
                opts=[swap_options(y,free,locked|new,*pt) for pt in loc]
                A,B=[sorted((opts[j].keys() & opts[j+2].keys())-{p,s}) for j in range(2)]
                if not A or not B: continue
                a,b=r.choice(A),r.choice(B)
                key=(p,min(a,b),max(a,b),s)
                if a==b or key in seen: continue
                ops=[(k,i,r.choice(o[t])) for (k,i),o,t in zip(loc,opts,[a,b,a,b])]
                if len({(k,j) for k,i,j in ops})<4: continue
                tmp=[m.copy() for m in y]
                for k,i,j in ops:
                    m=tmp[k]
                    m[i],m[j]=m[j],m[i]
                    if not legal(m): break
                else:
                    y=tmp
                    locked.update(new)
                    seen.add(key)
                    records.append([key,ops])
                    break
            else: break
        if len(records)==n: return y,records,restart
    raise RuntimeError('plant cap')

def matrices(y,edges):
    # Upper triangles of the two binary Gram matrices via sparse outer products.
    L,R=[],[]
    for side in range(2):
        rows,cols=[set() for _ in K],[set() for _ in K]
        for k in range(side,9,2):
            for i in edges[k]:
                a,b=y[k][i:i+2]
                assert a!=b
                rows[a].add(b)
                cols[b].add(a)
        for out,groups in [(L,rows),(R,cols)]:
            out.append(Counter(pair for g in groups for pair in combinations(sorted(g),2)))
    return L,R

def score(L,R):
    return [sum(n*R[1-i][pair] for pair,n in L[i].items()) for i in range(2)]

def joins(y,edges):
    out=[]
    for side in (0,1):
        left,right=defaultdict(set),defaultdict(set)
        for k,(m,f) in enumerate(zip(y,edges)):
            for i in f:
                if k%2==side: left[m[i]].add(m[i+1])
                else: right[m[i+1]].add(m[i])
        out.append(sorted((p,a,b,s) for p,U in left.items() for s,V in right.items()
                          for a,b in combinations(sorted((U & V)-{p,s}),2)))
    return out

def evaluate(y,free,edges,bins,arm,case,B):
    L,R=matrices(y,edges)
    obs=score(L,R)
    motifs=joins(y,edges)
    assert list(map(len,motifs))==obs
    null=[]
    for j in range(B):
        z=draw(y,free,rng(arm+'-N',case*B+j))
        h=perm(bins,rng(arm+'-P',case*B+j))
        a=score(*matrices(z,edges))
        # Permuting the even names by inverse h just indexes both axes by h.
        b=[sum(n*v[1][(h[i],h[k]) if h[i]<h[k] else (h[k],h[i])] for (i,k),n in u[0].items()) for u,v in [(L,R),(R,L)]]
        null.append([a,b])
    tails=[(1+sum(sum(d[k])>=sum(obs) for d in null))/(B+1) for k in range(2)]
    return dict(obs=obs,p=tails,call=bool(min(tails)<=.025 and max(tails)<=.05),
                motifs=motifs,null=null)

def main(eye):
    start=time.monotonic()
    x,f,e,b=inputs()
    name='eye' if eye else 'controls'
    data=dict(free=list(map(len,f)),edges=list(map(len,e)),bins=b)
    if eye:
        data.update(evaluate(x,f,e,b,'eye',0,999))
        print(data['obs'],data['p'])
    else:
        for arm in ['negative','positive']:
            cases=[]
            for i in range(24):
                y=draw(x,f,rng(arm,i))
                if arm=='positive': y,rec,restart=plant(y,f,e,rng('plant',i))
                d=evaluate(y,f,e,b,arm,i,199)
                if arm=='positive':
                    assert set(k for k,_ in rec)<=set(d['motifs'][0])
                    d.update(records=rec,restart=restart)
                cases.append(d)
            data[arm]=sum(d['call'] for d in cases)
            data[arm+'_cases']=cases
            print(arm,data[arm],[(sum(d['obs']),d['p']) for d in cases],flush=True)
    data['seconds']=time.monotonic()-start
    print(data['seconds'],data['free'],data['edges'])
    (OUT/(name+'.json')).write_text(json.dumps(data,separators=(',',':'))+'\n')

if __name__=='__main__': main(sys.argv[1:]==['eye'])
