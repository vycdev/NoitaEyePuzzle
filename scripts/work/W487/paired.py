"""Cross-panel prediction with exact conditional centering in each test panel."""
from screen import *
from functools import lru_cache

def prepare(runs):
    table=defaultdict(lambda:defaultdict(list))
    for j,a,w in runs:
        for x,m,y in zip(w,w[1:],w[2:]):
            table[m][j].append((ZERO[x],DIG[y][1]))
    data=[]
    for m,panels in sorted(table.items()):
        counts=Counter(y for L in panels.values() for _,y in L)
        flags=[sum(z[d] for L in panels.values() for z,y in L) for d in range(3)]
        n=sum(counts.values())
        fixed=[[0]*5 for d in range(3)]
        changes=[]
        for j,L in panels.items():
            zs=[z for z,y in L]
            ys=[y for z,y in L]
            if len(set(ys))==1 or len(set(zs))==1:
                for z,y in L:
                    for d in range(3):
                        fixed[d][y]+=z[d]
            else:
                changes.append((zs,ys,[sum(b) for b in zip(*zs)],Counter(ys)))
        if changes:
            data.append((fixed,changes,n,counts,flags))
    return data

@lru_cache(None)
def logodds(N,k,U,c):
    # N=train size +5, k=neutral train count, U=outcome count+1, c=neutral outcome count.
    p=U/N
    return math.log((c+5*p)/(k+5))-math.log((U-1-c+5*p)/(N-k))

def paired_score(G,R=None):
    s=[0.]*3
    for fixed,changes,n,counts,flags in G:
        total=[a[:] for a in fixed]
        held=[]
        for zs,ys,ks,hist in changes:
            if R:
                R.shuffle(zs)
            tab=[[0]*5 for _ in range(3)]
            for z,y in zip(zs,ys):
                for d in range(3):
                    tab[d][y]+=z[d]
                    total[d][y]+=z[d]
            held.append((len(zs),ks,hist,tab))
        for size,ks,hist,tab in held:
            for d,k in enumerate(ks):
                if 0<k<size:
                    for y,num in hist.items():
                        diff=tab[d][y]-num*k/size
                        s[d]+=diff*logodds(n-size+5,flags[d]-k,counts[y]-num+1,total[d][y]-tab[d][y])
    return s

def direct(runs):
    triples=[(j,x,m,y//5%5) for j,a,w in runs for x,m,y in zip(w,w[1:],w[2:])]
    S=[]
    for div in [25,5,1]:
        t=0
        for j in range(9):
            c=Counter()
            h=defaultdict(list)
            for k,x,m,y in triples:
                z=(x//div)%5==0
                if k==j:
                    h[m].append((z,y))
                else:
                    for a in (z,None):
                        for b in (y,None):
                            c[m,a,b]+=1
            for m,L in h.items():
                def gain(z,y):
                    p=(c[m,None,y]+1)/(c[m,None,None]+5)
                    return math.log((c[m,z,y]+5*p)/(c[m,z,None]+5)/p)
                for z,y in L:
                    t+=gain(z,y)-sum(gain(v,y) for v,_ in L)/len(L)
        S.append(t)
    return S

def checked(runs):
    g=prepare(runs)
    s=paired_score(g)
    assert max(abs(a-b) for a,b in zip(direct(runs),s))<1e-10
    return g,s

def test(runs,i,reference,alpha=.05):
    g,s=checked(runs)
    V=max(s)
    R=rng('paired-perm',i)
    p=tail([max(paired_score(g,R)) for _ in range(1999)],V)
    e=tail(reference,V)
    l,h=sorted([p['p'],e['p']])
    return dict(scores=s,winner=s.index(V),perm=p,euler=e,passed=l<=alpha/2 and h<=alpha)

if __name__=='__main__':
    start=time.monotonic()
    chart,runs=inputs()
    R=rng('paired-euler','shared')
    ref=[]
    for i in range(999):
        rr=[(j,a,walk(w,R)) for j,a,w in runs]
        ref.append(max(checked(rr)[1] if i<4 else paired_score(prepare(rr))))
    plants=[]
    for i in range(24):
        rr,target=plant(chart,runs,i)
        s=test(rr,i,ref)
        s['realized']=all(v>1e-10 for _,_,v in association(rr,i%3,target))
        s['detected']=s['passed'] and s['winner']==i%3 and s['realized']
        plants.append(s)
    count=sum(s['detected'] for s in plants)
    print(count,flush=True)
    res=dict(plants=plants,detections=count)
    if count>=18:
        null=[]
        for i in range(24):
            R=rng('paired-blank',i)
            null.append(test([(j,a,walk(w,R)) for j,a,w in runs],f'blank{i}',ref))
        res['null']=null
        if sum(s['passed'] for s in null)<=2:
            res['eye']=test(runs,'eye',ref,.025)
    res['seconds']=time.monotonic()-start
    (OUT/'paired.json').write_text(json.dumps(res,indent=2)+'\n')
