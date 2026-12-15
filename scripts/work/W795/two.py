"""Tightness of the one-size lower bound. Keep clocks for two different counts independent."""
from exception import *
from itertools import combinations

def tiny(E):
    r=rng('pair_tiny')
    stats=Counter()
    for n in (5,6):
        for b in old.partitions(n):
            for e in combinations(sorted(set(Counter(b).values())-{1}),2):
                ev=[(r.randrange(3),r.randrange(n),r.randrange(4)) for i in range(13)]
                E.load(ev,3,n)
                for s in 'RF':
                    ok=False
                    for a in product(range(n),repeat=3):
                        tab=defaultdict(set)
                        rest=[]
                        for v,(t,m,o) in zip(ev,requests(ev,b,a)):
                            if m in e:tab[t,m].add(o)
                            else:rest.append(v)
                        ok|=all(len(v)==1 for v in tab.values()) and old.direct(rest,a,b,s,None)
                    stats['tables']+=n**3
                    q=E.trial(b,e,s)
                    assert all((u[0]==3)==ok and u[0]!=4 for u in q)
                    stats['tiny_'+str(ok)]+=1
    # Include cases with three different nonsingleton sizes, one following a common draw.
    for i in range(36):
        n=9
        b=r.sample('AABBBCCCC',9)
        e=r.choice([(2,3),(2,4),(3,4)])
        s='RF'[i%2]
        ev=[(r.randrange(3),r.randrange(n),r.randrange(4)) for _ in range(14)]
        E.load(ev,3,n)
        ok=any(validate(ev,b,a,e,s) for a in product(range(n),repeat=3))
        q=E.trial(b,e,s)
        assert all((u[0]==3)==ok and u[0]!=4 for u in q)
        stats['n9_'+str(ok)]+=1
    return stats

def plants(E,prior=None):
    r=rng('pair_plant')
    out=[]
    for lang in range(2):
        for j in range(24):
            idx,B,f,s,b,a,dr=material('free',lang,j,r)
            e=tuple(sorted(r.sample(sorted(set(Counter(b).values())-{1}),2)))
            digits={m:[r.randrange(m) for _ in range(150)] for m in e}
            ws=[]
            for h,n in enumerate(old.P.LENS):
                z=r.randrange(len(old.P.kal(lang))-200)
                g=L.prev0(B,f)
                w=[W.C0[h],66,5][:f]
                for t,c in enumerate(old.P.kal(lang)[z:z+n-f]):
                    seq=b[a[g]:]+b[:a[g]]
                    ys=[y for y,x in enumerate(seq) if c==x]
                    m=len(ys)
                    o=digits[m][t] if m in e else L.ORD[s](m,dr[t])
                    g=[x for x in B if x!=g][ys[o]]
                    w.append(g)
                ws.append(w)
            ev,full=ranks(ws,B,f)
            assert validate(ev,b,a,e,s)
            if prior is None:
                E.load(ev)
                rows=E.trial(b,e,s,1.)
            else:
                rows=prior[len(out)]
                ix=[z for z in range(2) if rows[z][0]==4]
                if ix:
                    E.load(ev)
                    for i,v in zip(ix,E.trial(b,e,s,6.,ix)):rows[i]=v
            assert all(v[0]>=3 for v in rows)
            out.append(rows)
    return out

def pair_settings():
    return [(label,e,s) for label in menu() for e in combinations(sorted(set(Counter(books()[label]).values())-{1}),2) for s in 'RF']

def main():
    before=time.monotonic()
    E=ExceptionPair(two=True)
    stats=tiny(E)
    controls=plants(E)
    print(stats,Counter((x[0],y[0]) for x,y in controls),E.cpu,flush=True)
    opt=pair_settings()
    records=[]
    for name,d,ev,full in alltraces():
        E.load(ev,full=full)
        out=[]
        for label,e,s in opt:
            pair=E.trial(books()[label],e,s,.005)
            out.append(pair)
        print(name,d,Counter((x[0],y[0]) for x,y in out),E.cpu,flush=True)
        records.append([name,d,out])
        save('two.json',dict(controls=stats,plants=controls,settings=opt,fields='packet deck [[pair,clock] per setting]',
            entry='code nodes',rows=records,cpu=E.cpu,elapsed=time.monotonic()-before))
        if max(E.cpu)>236:break
    E.close()

if __name__=='__main__':main()
