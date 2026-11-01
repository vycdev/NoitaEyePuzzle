"""Step817: forward POSITION words; no labelled-deck update in this encoder."""
import itertools as it

def words(A, limit):
    return [w for n in range(limit+1) for w in it.product(range(A), repeat=n)]

def legal(k):
    N,r,g,S,D=k
    return (len(r)==len(set(r)) and all(0<=i<N for i in r)
            and set(g)=={0,1} and len(g)==len(r)
            and sorted(D)==list(range(N))
            and all(sorted(p)==list(range(N)) for p in S)
            and all(S[g[a]][r[b]]!=r[a] for a in range(len(r)) for b in range(len(r))))

def keys(N=4,A=2):
    for r in it.permutations(range(N), A):
        for g in it.product(range(2), repeat=A):
            if set(g)!={0,1}: continue
            choices=[]
            for c in range(2):
                rc={r[a] for a in range(A) if g[a]==c}
                choices.append([p for p in it.permutations(range(N)) if not rc.intersection(p[i] for i in r)])
            for s0 in choices[0]:
                for s1 in choices[1]:
                    yield (N,r,g,(s0,s1),tuple(range(N)))

def sources(g,A=2):
    ws=words(A,4)
    ans=[]
    for p in ws:
        for q in ws:
            if len(p)+len(q)>4: continue
            for a in range(A):
                for b in range(A):
                    if g[a]==g[b]: continue
                    for s in ws:
                        if len(p)+len(q)+len(s)<=4:
                            ans.append(dict(schema='II',p=p,q=q,a=a,b=b,s=s,x=p+(a,)+s,y=q+(b,)+s,d=len(q)-len(p)))
    return ans

def encode(k,w,fault=None):
    N,r,g,S,D=k
    P=tuple(range(N)); out=[]; states=[tuple(D)]
    for a in w:
        if fault=='class': a_class=1-g[a]
        else: a_class=g[a]
        Q=S[a_class]
        if fault=='inverse': Q=tuple(Q.index(i) for i in range(N))
        if fault=='emit_after':
            P=tuple(P[Q[i]] for i in range(N))
        out.append(D[P[r[a]]])
        if fault!='emit_after':
            P=tuple(Q[P[i]] for i in range(N)) if fault=='reverse_word' else tuple(P[Q[i]] for i in range(N))
        states.append(tuple(D[P[i]] for i in range(N)))
    return tuple(out),states

def canon(w):
    d={}; return tuple(d.setdefault(v,len(d)) for v in w)

def iso(x,y):
    return len(x)==len(y) and canon(x)==canon(y)

def case(k,f,fault=None,names=None):
    x,stx=encode(k,f['x'],fault)
    y,sty=encode(k,f['y'],fault)
    if fault=='independent_reset':
        N,r,g,S,D=k
        y,sty=encode((N,r,g,S,tuple(reversed(D))),f['y'])
    if names:
        x=tuple(names[0][z] for z in x); y=tuple(names[1][z] for z in y)
    if f['schema']=='II':
        i,j=len(f['p']),len(f['q'])
        vals=[iso(x[i+1:],y[j+1:]),iso(x[i:],y[j:]),iso(x,y),sum((u==v)<<t for t,(u,v) in enumerate(zip(x[i+1:],y[j+1:])))]
    else:
        vals=[True,iso(x,y),iso(x,y),sum((u==v)<<t for t,(u,v) in enumerate(zip(x,y)))]
    return dict(status='EXACT',key=k,source=f,names=names,x=x,y=y,states_x=stx,states_y=sty,values=vals)

def record(k,kid,ss):
    ww=words(len(k[1]),5); ix={w:i for i,w in enumerate(ww)}
    tr=[encode(k,w)[0] for w in ww]
    obs=[]
    for f in ss:
        x,y=tr[ix[f['x']]],tr[ix[f['y']]]; i,j=len(f['p']),len(f['q'])
        obs.append([int(iso(x[i+1:],y[j+1:])),int(iso(x[i:],y[j:])),int(iso(x,y)) if len(x)==len(y) else -1,
                    sum((u==v)<<t for t,(u,v) in enumerate(zip(x[i+1:],y[j+1:]))),int(x[i]==y[j])])
    return dict(id=kid,status='EXACT',key=k,traces=tr,outcomes=obs)
