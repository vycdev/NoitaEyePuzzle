"""B: absent-storage rebuild, label->site actions; KMP observer."""
import math

def invert(arr):
    inv=[0]*len(arr)
    for x,y in enumerate(arr): inv[y]=x
    return inv

def orbit(key,w):
    N=key['N']; pos=list(range(N)); inverse_actions=[invert(u) for u in key['U']]; v=[]
    for a in w:
        v.append(pos.index(key['R'][a]))
        pos=[inverse_actions[a][x] for x in pos]
    P=invert(pos); seen=[False]*N; cc=[]; where={}
    for x in range(N):
        if seen[x]: continue
        walk=[]; z=x
        while not seen[z]:
            seen[z]=True; where[z]=(len(cc),len(walk)); walk.append(z); z=P[z]
        cc.append(walk)
    L=1; order=1
    for x in v: L=math.lcm(L,len(cc[where[x][0]]))
    for c in cc: order=math.lcm(order,len(c))
    E=len(w)*L
    def at(x,n):
        c,i=where[x]; return cc[c][(i+n)%len(cc[c])]
    def check(d):
        h=d//len(w); s=d%len(w)
        for j,x in enumerate(v):
            other=j+s; y=at(v[other%len(w)],h+int(other>=len(w)))
            if x!=y: return [d,False,j,x,y]
        return [d,True,-1,-1,-1]
    phase=[check(d) for d in range(1,E+1)]; p=min(x[0] for x in phase if x[1])
    eq=[[j,x,at(v[(j+p)%len(w)],(j+p)//len(w))] for j,x in enumerate(v)]
    n=p; factors=[]; q=2
    while q*q<=n:
        if n%q==0:
            factors.append(q)
            while n%q==0: n//=q
        q+=1
    if n>1: factors.append(n)
    return dict(P=P,cycles=cc,v=v,L=L,order=order,E=E,phase=phase,least=p,
        certificate=dict(period=p,equalities=eq,prime_failures=[[q,p//q,*check(p//q)[2:]] for q in factors]))

def physical(key,w,rule,count):
    pos=invert(key['D']); back=[invert(u) for u in key['U']]; yy=[]
    for t in range(count):
        a=w[t%len(w)]
        if rule=='M1': pos=[back[a][x] for x in pos]
        yy.append(pos.index(key['R'][a]))
        if rule!='M1': pos=[back[a][x] for x in pos]
        if rule=='M2' and (t+1)%len(w)==0: pos=invert(key['D'])
    return yy,invert(pos)

def inverse(key,wire,source,known):
    pos=invert(key['D']); back=[invert(u) for u in key['U']]; readers={x:a for a,x in enumerate(key['R'])}
    out=[]; good=True
    for y in wire:
        if not good: out.append(-1); continue
        a=readers.get(pos[y],-1); out.append(a)
        if a<0: good=False
        else: pos=[back[a][x] for x in pos]
    eq=out==source
    replay=(known if eq else physical(key,out,'ORIGINAL',len(out))[0]) if good else []
    return dict(letters=out,valid=good,source_equal=eq,replay=replay)

def least_word(word):
    pi=[0]*len(word)
    for i in range(1,len(word)):
        j=pi[i-1]
        while j and word[i]!=word[j]: j=pi[j-1]
        if word[i]==word[j]: j+=1
        pi[i]=j
    candidate=len(word)-pi[-1]
    return candidate if len(word)%candidate==0 else len(word)

def actual_period(key,w,rule,ob):
    k=len(w); sites=ob['v'][:]
    if rule=='ORIGINAL': return dict(least=ob['least'],E=ob['E'],L=ob['L'],v=sites,candidate_checks=0)
    if rule=='M1':
        pos=list(range(key['N'])); sites=[]
        for a in w:
            back=invert(key['U'][a]); pos=[back[x] for x in pos]; sites.append(pos.index(key['R'][a]))
    loc={x:(c,i) for c in ob['cycles'] for i,x in enumerate(c)}
    L=1
    if rule!='M2':
        for x in sites: L=math.lcm(L,len(loc[x][0]))
    E=k*L
    valid_periods=[]; candidates=[d for d in range(1,E+1) if E%d==0]
    for d in candidates:
        ok=True
        for j,x in enumerate(sites):
            c,i=loc[sites[(j+d)%k]]
            rhs=sites[(j+d)%k] if rule=='M2' else c[(i+(j+d)//k)%len(c)]
            if x!=rhs: ok=False; break
        if ok: valid_periods.append(d)
    return dict(least=min(valid_periods),E=E,L=L,v=sites,candidate_checks=len(candidates))

def compute(key,w,rule):
    ob=orbit(key,w); count=ob['E']*2; source=[w[t%len(w)] for t in range(count)]
    wire,final=physical(key,w,rule,count); original,_=physical(key,w,'ORIGINAL',count)
    copy,copyfinal=physical(key,w,rule,count); reset,resetfinal=physical(key,w,rule,len(w))
    mismatch=[i for i in range(count) if wire[i]!=original[i]]
    first=None
    if mismatch:
        t=mismatch[0]; state=physical(key,w,rule,t)[1]
        if rule=='M1':
            pos=invert(state); back=invert(key['U'][source[t]]); state=invert([back[x] for x in pos])
        expected=physical(key,w,'ORIGINAL',t)[1]
        first=[t,source[t],wire[t],original[t],state,expected]
    inv=inverse(key,wire,source,original); p=least_word(wire)
    return dict(orbit=ob,physical=dict(rule=rule,wire=wire,original=original,final=final,first_failure=first,
        actual_period=actual_period(key,w,rule,ob),failures=len(mismatch),doubles=sum(wire[i]==wire[i-1] for i in range(1,count))),
        inverse=inv,observer=dict(least=p,envelope_return=wire[:ob['E']]==wire[ob['E']:],word_length=count),
        decision=dict(original_valid=not mismatch and inv['valid'] and inv['source_equal'],period_agrees=p==ob['least']),
        copy=dict(wire=copy,final=copyfinal),reset=dict(initial=key['D'],wire=reset,final=resetfinal))
