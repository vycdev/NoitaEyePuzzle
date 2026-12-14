from test652 import *
start=time.monotonic()
rows=[]
for lang in ('EN','FI'):
    runs=book(lang)
    sets=[list(choices(runs,n)) for n in lens]
    for k in range(12):
        g=rng(lang,k)
        indices=[0 if k==0 else len(s)-1 if k==1 else g.randrange(len(s)) for s in sets]
        texts=[v[i][1] for v,i in zip(sets,indices)]
        abc=sorted(set(''.join(texts)))
        moves=dict(zip(abc,g.sample(range(1,83),len(abc))))
        xs=[[66]+[(66+sum(moves[c] for c in s[:i]))%83 for i in range(1,len(s)+1)] for s in texts]
        t=sum((triples(x,s) for x,s in zip(xs,texts)),[])
        assert all((v-u)%83==moves[c] for c,u,v in t)
        complete(t,1)
        dom=[{},{}]
        for p,(x,opts) in enumerate(zip(xs,sets)):
            for m,results in enumerate(scan(x,opts)):
                assert results[indices[p]][2]<0
                dom[m][p]=[triples(x,s) for (_,s),h in zip(opts,results) if h[2]<0]
        for m in range(2):
            witness,nodes=join(dom[m],m)
            assert witness not in (None,'cap')
            selected=sum((dom[m][i][j] for i,j in witness),[])
            complete(selected,m)
            rows.append([lang,k,m,[len(v) for v in dom[m].values()],nodes])
        print(lang,k,rows[-2:],flush=True)
report={'tests':rows,'seconds':time.monotonic()-start}
(O/'decoys.json').write_text(json.dumps(report)+'\n')
