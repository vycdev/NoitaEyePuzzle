"""Agreement level masses determine exact finite best-of-B plant probabilities."""
from exact import *

def panel(runlist,proj,d):
    laws=[]
    for (_,_,w),(M,L) in zip(runlist,proj):
        # Multiplicity by agreement contribution on variable vertices
        levels=Counter()
        items=Counter()
        for key,v in L:
            triples=tuple(tuple(a[d]) for a in key)
            score=sum(2*h-x-y for x,y,h in triples)
            items[score,triples]+=v
            levels[score]+=v
        n=sum(levels.values())
        mass={}
        t=0
        for k,m in sorted(levels.items()):
            mass[k]=[F(m,n),F((t+m)**256-t**256,n**256),F(int(k==max(levels)))]
            t+=m
        tmp=[]
        for (k,key),v in items.items():
            tmp.append((dict(zip(M,key)),[x*F(v,levels[k]) for x in mass[k]]))
        laws.append(tmp)
    base=defaultdict(Counter)
    for (_,_,w),(M,L) in zip(runlist,proj):
        for x,m,y in zip(w,w[1:],w[2:]):
            base[m]['n']+=1
            if m not in M:
                base[m]['x']+=ZERO[x][d]
                base[m]['y']+=ZERO[y][1]
                base[m]['h']+=ZERO[x][d]*ZERO[y][1]
    result=[F(0)]*3
    total=result.copy()
    for setting in product(*laws):
        u={m:r.copy() for m,r in base.items()}
        for add,masses in setting:
            for m,(x,y,h) in add.items():
                u[m]['x']+=x
                u[m]['y']+=y
                u[m]['h']+=h
        r=sum(v['h']-F(v['x']*v['y'],v['n']) for v in u.values())
        for mode in range(3):
            mass=math.prod(t[mode] for _,t in setting)
            total[mode]+=mass
            if r>0: result[mode]+=mass
    assert total==[1,1,1]
    return result

def quota(ps):
    # Floating point only after exact individual panel and sign probabilities
    v=[1.]
    for p in ps:
        for i in range(8):
            v=[a*(1-p)+b*p for a,b in zip(v+[0.],[0.]+v)]
    return sum(v[18:])

if __name__=='__main__':
    start=time.monotonic()
    P=json.load(open(OUT/'projection.json'))['P']
    runs=source()
    table=[]
    for j in range(9):
        I=[k for k,r in enumerate(runs) if r[0]==j]
        table.append([panel([runs[k] for k in I],[P[k] for k in I],d) for d in range(3)])
    rows=[]
    for g in combinations(range(9),3):
        q=[]
        for mode in range(3):
            ps=[]
            for d in range(3):
                x,y,z=[table[j][d][mode] for j in g]
                ps.append(float(x*y+y*z+x*z-2*x*y*z))
            q.append([ps,quota(ps)])
        rows.append([g,q])
    for m in range(3): print(m,max((q[m][1],g,q[m][0]) for g,q in rows))
    ans=dict(panel=[[[float(x) for x in a] for a in b] for b in table],rows=rows,seconds=time.monotonic()-start)
    (OUT/'design.json').write_text(json.dumps(ans)+'\n')
