"""Full Finnish controls with one indispensable bad card on a known square."""
from pairs import *
from test import plant
from itertools import product

def construct(cid,e,mode):
    c,wires,js,word,first,d,U,V=plant(cid,e,mode,'square')
    gen=rng('terminal-square',cid,e,mode)
    original=[seq[:] for seq in js]
    spans=[20,20,20,5,0,0,0,0,0]
    heads=[w[:len(w)-n] for w,n in zip(wires,spans)]
    pairs={(w[i-1],w[i-2] if i>2 else c.B[0]) for w in heads for i in range(c.frame+1,len(w))}
    decks={i:[x for x in c.B if x!=i] for i in c.B}
    def outputs(g,h,t):
        row=(U[g]-V[h]+c.tape[t])%30
        return [decks[g][c.Q[row][j]] for j in c.C]
    def support(g,t,z):
        y=decks[g].index(z)
        return {(r-c.tape[t])%30 for r in range(30) if c.D[r][y]>=0}
    def path(w,g,h):
        # Determine two intervening letters, then both target cards.
        t=len(w)-c.frame
        for a in outputs(w[-1],w[-2],t):
            for b in outputs(a,w[-1],t+1):
                if h in outputs(b,a,t+2) and g in outputs(h,b,t+3):
                    return [a,b,h,g]
        return None
    for attempt in range(1,501):
        x,y,h,k=gen.sample(range(83),4)
        corners=[(x,h),(x,k),(y,h),(y,k)]
        if (y,k) in pairs:continue
        pos=[w[:] for w in heads]
        for p,(g,earlier) in enumerate(corners):
            w=pos[p]
            S=set(range(30))
            for i in range(spans[p]//5):
                step=path(w,g,earlier)
                if step is None:break
                w.extend(step)
                t=len(w)-c.frame
                options=outputs(g,earlier,t)
                z=min(options,key=lambda z:len(S&support(g,t,z)))
                S&=support(g,t,z)
                w.append(z)
            if len(w)!=len(wires[p]) or (p!=3 and len(S)!=1):break
        else:
            hits=[(p,i) for p,w in enumerate(pos) for i in range(c.frame+2,len(w))
                  if w[i-2:i]==[k,y]]
            if hits!=[(3,len(pos[3])-1)]:continue
            bad=[w[:] for w in pos]
            t=len(pos[3])-1-c.frame
            candidates=[z for z in decks[y] if z not in outputs(y,k,t) and support(y,t,z)]
            if not candidates:continue
            bad[3][-1]=gen.choice(candidates)
            return c,pos,bad,first,d,U,V,corners,attempt,original
    raise AssertionError((cid,e,mode))

def review(solver,other,cid,e,mode):
    c,pos,bad,r,d,U,V,keys,tries,original=construct(cid,e,mode)
    assert sum(a!=b for v,w in zip(pos,bad) for a,b in zip(v,w))==1
    assert pos[3][-1]!=bad[3][-1]
    result=dict(cid=cid,e=e,mode=mode,attempts=tries,corners=keys)
    for label,w in (('positive',pos),('negative',bad)):
        ys,_=I.traces(c,w)
        R,edges,rev,events=groups(c,w,ys)
        assert r in R and all(edges.values())
        residues=[sorted(rev[pair]) for pair in keys]
        assert [len(z) for z in residues[:3]]==[1,1,1]
        possible=[(a-b-h+k)%30 for a,b,h,k in product(*residues)]
        assert (0 in possible)==(label=='positive')
        if label=='positive':
            js=[read(c,row,y,r,U,V) for row,y in zip(w,ys)]
            replay(c,w,ys,r,U,V,js)
            result['changed']=sum(x!=y for s,v in zip(js,original) for x,y in zip(s,v))
            assert result['changed']<=65
        else:
            result['residues']=residues
            result['forced']=(residues[1][0]+residues[2][0]-residues[0][0])%30
            assert result['forced'] not in residues[3]
            assert all((U[g]-V[h])%30 in S for (g,h),S in rev.items() if (g,h)!=keys[-1])
        a,H=shared(solver,30,83,edges,rev,e,d,(2,2))
        b,uv=independent(other,30,83,edges,rev,(2,2))
        assert a['status']==b['status']==('yes' if label=='positive' else 'proof')
        if H is not None:replay(c,w,ys,min(R),*signs(H,e,d))
        if uv is not None:replay(c,w,ys,min(R),*uv)
        result[label]=[a,b]
    return result

if __name__=='__main__':
    I.prepare()
    t=monotonic()
    with process('shared') as solver,process('rows') as other:
        rows=[review(solver,other,cid,e,mode) for cid,e,mode in
              product(IDS,(1,-1),('literal','arbitrary'))]
    save('cycles',dict(wall=monotonic()-t,rows=rows))
    print(len(rows),max(z['attempts'] for z in rows),max(z['changed'] for z in rows))
    print(rows[0])
