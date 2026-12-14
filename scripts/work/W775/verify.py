"""Cross-check matched-stop singletons, exact tiny packing and order graphs."""
from common import *
import os
os.environ['W764_SCAN']=str(GEN/'scan764')
import scanrun
import mono
sys.path.insert(0,str(HERE))
import controls

def matched():
    # W764 takes a phase k rather than a state. Index the published seed once.
    p,G=L.P,L.G
    baby={pow(G,i,p):i for i in range(46341)}
    inv=pow(G,-46341,p)
    x=W.S0
    k=None
    for j in range(46341):
        if x in baby:
            k=(j*46341+baby[x])%(p-1)
            break
        x=x*inv%p
    assert pow(G,k,p)==W.S0
    name,w,d=next(packets())
    rows=[]
    for i,f in itertools.product(range(3),(1,3)):
        key,sig=L.NAMED[i];B=d[key]
        ev=trace(w,B,f)
        phase=(k+[9,82,83][i])%(p-1)
        assert pow(G,phase,p)==sig
        T=max(t for g,y,t in ev)+1
        dr=L.draws(sig,T)
        for label,turn in [('slot',slot(B)),('constant',[0]*83),('binary',[j%2 for j in range(83)]),('ternary',[j%3 for j in range(83)])]:
            cons=events(ev,turn)
            ref=len(L.quick_forced(cons,dr))
            for direction in (0,1):
                q=scanrun.run(cons,T,direction,phase,phase+1,83,256)
                assert q['kept']==[(phase,sig,ref)]
            size=[]
            for s in 'RF':
                r=L.stage2(cons,dr,s,27)
                assert set(L.quick_forced(cons,dr))<=set(r['forced'])
                size.append(float(r['frac']))
            rows.append([i,f,label,ref,*size])
    return rows

def relation(q,cons,n):
    ords={}
    for b in q:
        for y,t in cons.get(b,[]):
            r=sum((b-y+i)%n in q for i in range(y))
            assert ords.setdefault(t,r)==r
    return {(i,j) for i in ords for j in ords if ords[i]<ords[j]}

def monotone():
    rng=random.Random(775)
    count=0; edges=0
    for i in range(80):
        n=5+i%3
        cons=defaultdict(list)
        for _ in range(rng.randint(9,24)):
            cons[rng.randrange(n)].append((rng.randrange(n),rng.randrange(7)))
        q,_=mono.pools(cons,n)
        req=[relation(p,cons,n) for p in q]
        e={(i,j) for i,j in itertools.combinations(range(len(q)),2) if not set(q[i]).intersection(q[j]) and not any((t,s) in req[j] for s,t in req[i])}
        best=0
        for book in controls.partitions(n):
            groups=[tuple(g) for g in L.make_pools(book).values() if len(g)>1]
            if any(g not in q for g in groups):continue
            if all(pair in e for pair in itertools.combinations(sorted(q.index(g) for g in groups),2)):
                best=max(best,n-len(set(book)))
        for alt in (0,1):
            for target in {max(1,best),best+1}:
                r=mono.run(cons,n,q,alt,2,target)
                assert not r['cap'] and r['edges']==len(e) and r['hit']==int(target<=best)
                count+=1
        edges+=len(e)
    # Large supplied-key plants with their own irregular thresholds per letter.
    rows=[]
    for lang in (0,1):
        for j in range(12):
            B,f,s,book,turn,dr=controls.material(rng,'A',lang,j,136)
            sizes=Counter(book)
            thr={l:sorted(rng.sample(range(1,L.P),m-1)) for l,m in sizes.items()}
            alpha=W.ALPHA[lang];txt=controls.P.kal(lang)
            wires=[]
            for i,L0 in enumerate(controls.P.LENS):
                g=L.prev0(B,f)
                wire=[W.C0[i],66,5][:f]
                a=rng.randrange(len(txt)-150)
                for t,c in enumerate(txt[a:a+L0-f]):
                    l=alpha.index(c)
                    cycle=book[turn[g]:]+book[:turn[g]]
                    rank=[y for y,k in enumerate(cycle) if k==l][sum(u<=dr[t] for u in thr[l])]
                    g=[x for x in B if x!=g][rank]
                    wire.append(g)
                wires.append(wire)
            cons=events(trace(wires,B,f),turn)
            edgeset=set()
            for group in L.make_pools(book).values():
                edgeset|=relation(group,cons,82)
            assert all(dr[i]<dr[j] for i,j in edgeset)
            rows.append(len(edgeset))
    return dict(tiny=80,decisions=count,tiny_edges=edges,planted_order_edges=rows)
if __name__=='__main__':
    start=time.monotonic()
    rows=matched()
    print(rows,flush=True)
    tests=monotone()
    print(tests)
    save('verify',dict(fields='stop frame turn quarter R_bound F_bound',rows=rows,mono=tests,elapsed=time.monotonic()-start))
