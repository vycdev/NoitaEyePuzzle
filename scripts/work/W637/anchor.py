"""Look up linked anchors by their first four cells. Independent pair counts."""
from screen import sources,base,rng,OUT
from replay import windows,read,prefix,tokens
import json,time,itertools as it
from collections import Counter,defaultdict

def candidates(X,Y):
    right=defaultdict(list)
    for q,j,y in Y:right[tuple(y[:4])].append((q,j,y))
    return [(p,i,q,j,x+y) for p,i,x in X for q,j,y in right[tuple(x[:4])] if p!=q]

def counts(a,b,X,Y):
    s=a+b
    edges=[(j,k) for k,v in enumerate(s) for j in range(k) if s[j]==v]
    k=len(a)
    out=Counter()
    for p,i,q,j,v in candidates(X,Y):
        out['stem']+=1
        exact=base.code(s)==base.code(v)
        out['exact']+=exact
        out['equalities']+=all(v[i]==v[j] for i,j in edges)
        out['split']+=len(set(zip(s,v)))==len(set(v))
    # Exhaustive scan, including placements ruled out by the index.
    ref=Counter()
    for p,i,x in X:
        for q,j,y in Y:
            if p==q:continue
            ref['menu']+=1
            if x[1]!=y[1] or x[2]!=y[2] or x[3]!=y[3]:continue
            w=x+y
            # arbitrary initial flags. S can be distinct but must remain S
            z=s[:k]+['different']+s[k+1:] if x[0]!=y[0] else s
            ref['freeS']+=prefix(z,w)==len(s)
            if x[0]!=y[0]:continue
            ref['stem']+=1
            ref['exact']+=prefix(s,w)==len(s)
            ref['equalities']+=(k<5 or x[1]==x[4]) and (k<6 or len(b)<6 or x[5]==y[5])
            ref['split']+=all(s[h]==s[g] for h in range(len(s)) for g in range(h) if w[h]==w[g])
    assert all(out[k]==ref[k] for k in ('stem','exact','equalities','split'))
    return ref

if __name__=='__main__':
    start=time.monotonic()
    a,b=sources()[1];a,b=a[2],b[0];assert (a,b)==('SILMIN','SILMÄN')
    d={};rows=read()
    for m,n in it.product(range(4,7),repeat=2):
        s,t=a[:m],b[:n]
        for mode in range(2):
            assert base.code(tokens([s],mode)+tokens([t],mode))==base.code(s+t)
        X,Y=windows(rows,m),windows(rows,n)
        d[f'{m}-{n}']=counts(list(s),list(t),X,Y)
    for i in range(1,25):
        r=rng('anchor',i)
        h=dict(zip(dict.fromkeys(a+b),r.sample(range(83),7)))
        x,y=[[h[c] for c in z] for z in [a,b]]
        X=[('p',0,x)];Y=[('q',0,y)]
        assert counts(list(a),list(b),X,Y)['exact']==1
        y[5]=min(set(range(83))-set(h.values()))
        assert not counts(list(a),list(b),X,Y)['equalities']
    d['seconds']=time.monotonic()-start
    print(d)
    (OUT/'anchor.json').write_text(json.dumps(d,indent=1)+'\n')
