"""Step817: separate labelled-deck evolution, key completion and validator.

No imports of primary/pipeline or historical scientific modules.
"""
import itertools
import hashlib
import json

def dumps(o): return json.dumps(o,sort_keys=True,separators=(',',':'))

def vocabulary(A,L):
    levels=[()]; ans=[()]
    for _ in range(L):
        levels=[v+(a,) for v in levels for a in range(A)]
        ans.extend(levels)
    return ans

def allowed(k):
    N,r,g,S,D=k
    if len(set(r))!=len(r) or any(i<0 or i>=N for i in r) or len(g)!=len(r) or sorted(set(g))!=[0,1]: return False
    if len(S)!=2 or sorted(D)!=list(range(N)) or any(sorted(t)!=list(range(N)) for t in S): return False
    for a in range(len(r)):
        for b in range(len(r)):
            deck=list(D)
            first=deck[r[a]]
            deck=[deck[S[g[a]][i]] for i in range(N)]
            if first==deck[r[b]]: return False
    return True

def completions(N,r,forbidden):
    other=[i for i in range(N) if i not in r]
    permitted=[i for i in range(N) if i not in forbidden]
    ans=[]
    for targets in itertools.permutations(permitted,len(r)):
        unused=[i for i in range(N) if i not in targets]
        for tail in itertools.permutations(unused):
            s=[None]*N
            for i,v in zip(r,targets): s[i]=v
            for i,v in zip(other,tail): s[i]=v
            ans.append(tuple(s))
    return sorted(ans)

def keys(N=4,A=2):
    # Different generator: inject all A-tuples; complete partial maps by allowed images.
    for r in itertools.product(range(N),repeat=A):
        if len(set(r))!=A: continue
        for g in itertools.product((0,1),repeat=A):
            if len(set(g))!=2: continue
            c0=completions(N,r,{r[a] for a in range(A) if g[a]==0})
            c1=completions(N,r,{r[a] for a in range(A) if g[a]==1})
            for u in c0:
                for v in c1: yield (N,r,g,(u,v),tuple(range(N)))

def sources(g,A=2):
    vs=vocabulary(A,4); ans=[]
    for p in vs:
        for q in vs:
            for a in range(A):
                for b in range(A):
                    if g[a]==g[b]: continue
                    for s in vs:
                        if len(p)+len(q)+len(s)>4: continue
                        ans.append(dict(schema='II',p=p,q=q,a=a,b=b,s=s,x=p+(a,)+s,y=q+(b,)+s,d=len(q)-len(p)))
    return ans

def authenticate(k,f):
    g=k[2]; x,y=f['x'],f['y']
    if f['schema']=='I':
        return 1<=len(x)==len(y)<=4 and x!=y and all(g[a]==g[b] for a,b in zip(x,y))
    p,q,a,b,s=f['p'],f['q'],f['a'],f['b'],f['s']
    return (len(p)+len(q)+len(s)<=4 and g[a]!=g[b]
            and tuple(x)==tuple(p)+(a,)+tuple(s) and tuple(y)==tuple(q)+(b,)+tuple(s)
            and f['d']==len(q)-len(p))

def evolve(k,w):
    N,r,g,S,D=k; deck=list(D); outputs=[]; snapshots=[tuple(deck)]
    for a in w:
        outputs.append(deck[r[a]])
        old=deck[:]
        deck=[old[S[g[a]][i]] for i in range(N)]
        snapshots.append(tuple(deck))
    # Decoder is a second pass from RESET, never from final state.
    deck=list(D); decoded=[]
    for c in outputs:
        candidates=[a for a in range(len(r)) if deck[r[a]]==c]
        if len(candidates)!=1: raise ValueError('ambiguous/missing readout')
        a=candidates[0]; decoded.append(a)
        old=deck[:]; deck=[old[S[g[a]][i]] for i in range(N)]
    if tuple(decoded)!=tuple(w): raise ValueError('decoder replay')
    return tuple(outputs),snapshots

def bijective(x,y):
    if len(x)!=len(y): return False
    forward={}; backward={}
    for a,b in zip(x,y):
        if a in forward and forward[a]!=b: return False
        if b in backward and backward[b]!=a: return False
        forward[a]=b; backward[b]=a
    return True

def expected(k,f,names=None):
    if not allowed(k): raise ValueError('illegal key')
    if not authenticate(k,f): raise ValueError('unauthenticated source relation/offset')
    x,dx=evolve(k,f['x']); y,dy=evolve(k,f['y'])
    if names:
        if any(sorted(n)!=list(range(k[0])) for n in names): raise ValueError('noninjective naming')
        x=tuple(names[0][a] for a in x); y=tuple(names[1][b] for b in y)
    if f['schema']=='II':
        i,j=len(f['p']),len(f['q'])
        mask=0
        for h in range(len(f['s'])):
            if x[i+1+h]==y[j+1+h]: mask+=2**h
        vals=[bijective(x[i+1:],y[j+1:]),bijective(x[i:],y[j:]),bijective(x,y),mask]
    else:
        mask=sum(2**i for i in range(len(x)) if x[i]==y[i])
        vals=[True,bijective(x,y),bijective(x,y),mask]
    return dict(status='EXACT',key=k,source=f,names=names,x=x,y=y,states_x=dx,states_y=dy,values=vals)

def validate_case(obj,report):
    # Strict JSON round trip, parser and semantic recreation.
    obj=json.loads(dumps(obj)); parsed=json.loads(report)
    if obj.get('status')!='EXACT' or parsed.get('status')!='EXACT': raise ValueError('not exact')
    exp=expected(obj['key'],obj['source'],obj['names'])
    if dumps(exp)!=dumps(obj): raise ValueError('semantic reconstruction mismatch')
    if parsed!=dict(status='EXACT',semantic_sha256=hashlib.sha256(dumps(obj).encode()).hexdigest(),values=obj['values']):
        raise ValueError('report/parser mismatch')
    return True

def record(k,kid,ss):
    ww=vocabulary(len(k[1]),5); index={w:i for i,w in enumerate(ww)}
    tr=[evolve(k,w)[0] for w in ww]; obs=[]
    for f in ss:
        if not authenticate(k,f): raise ValueError('source')
        left,right=tr[index[f['x']]],tr[index[f['y']]]
        l,r=len(f['p']),len(f['q']); mask=0
        for j in range(len(f['s'])):
            if left[l+1+j]==right[r+1+j]: mask|=1<<j
        obs.append([int(bijective(left[l+1:],right[r+1:])),int(bijective(left[l:],right[r:])),
                    int(bijective(left,right)) if len(left)==len(right) else -1,mask,int(left[l]==right[r])])
    return dict(id=kid,status='EXACT',key=k,traces=tr,outcomes=obs)

def row_report(obj):
    outcomes=obj['outcomes']
    return dumps(dict(id=obj['id'],status='EXACT',pairs=len(outcomes),
                      suffix_iso=sum(v[0] for v in outcomes),tail_iso=sum(v[1] for v in outcomes),
                      semantic_sha256=hashlib.sha256(dumps(obj).encode()).hexdigest()))

def validate_domain(domain,report):
    parsed=json.loads(report)
    if parsed.get('status')!='EXACT' or parsed.get('keys')!=3456: raise ValueError('domain report')
    if len(domain)!=3456 or len(set(domain))!=3456: raise ValueError('missing/duplicate legal key')
    if list(domain)!=list(keys()): raise ValueError('incomplete or changed legal key domain')
    if parsed.get('sha256')!=hashlib.sha256(dumps(domain).encode()).hexdigest(): raise ValueError('domain seal')
    return True
