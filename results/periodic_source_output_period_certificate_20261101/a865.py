"""A: chronological site->label deck; direct powers and divisor word observer."""
import math

def compose(f,g): return [f[g[x]] for x in range(len(g))]
def cycles(p):
    seen=set(); out=[]
    for x in range(len(p)):
        if x not in seen:
            cc=[]; y=x
            while y not in seen: seen.add(y); cc.append(y); y=p[y]
            out.append(cc)
    return out

def power(p,x,n):
    for _ in range(n): x=p[x]
    return x

def orbit(key,w):
    N=key['N']; P=list(range(N)); v=[]
    for a in w:
        v.append(P[key['R'][a]])
        P=compose(P,key['U'][a])
    cc=cycles(P); lens={x:len(c) for c in cc for x in c}
    L=math.lcm(*(lens[x] for x in v)); order=math.lcm(*(len(c) for c in cc)); E=len(w)*L
    def check(d):
        h,s=divmod(d,len(w))
        for j,x in enumerate(v):
            j2=(j+s)%len(w); carry=(j+s)//len(w)
            y=power(P,v[j2],(h+carry)%lens[v[j2]])
            if x!=y: return [d,False,j,x,y]
        return [d,True,-1,-1,-1]
    phase=[check(d) for d in range(1,E+1)]
    p=next(r[0] for r in phase if r[1])
    eq=[]
    for j,x in enumerate(v):
        h,s=divmod(p,len(w)); y=power(P,v[(j+s)%len(w)],(h+(j+s)//len(w))%lens[v[(j+s)%len(w)]])
        eq.append([j,x,y])
    primes=[q for q in range(2,p+1) if p%q==0 and all(q%z for z in range(2,math.isqrt(q)+1))]
    fails=[[q,p//q,*check(p//q)[2:]] for q in primes]
    return dict(P=P,cycles=cc,v=v,L=L,order=order,E=E,phase=phase,least=p,
        certificate=dict(period=p,equalities=eq,prime_failures=fails))

def physical(key,w,rule,count):
    deck=key['D'][:]; wire=[]
    for t in range(count):
        a=w[t%len(w)]
        if rule=='M1':
            deck=compose(deck,key['U'][a]); y=deck[key['R'][a]]
        else:
            y=deck[key['R'][a]]; deck=compose(deck,key['U'][a])
        wire.append(y)
        if rule=='M2' and (t+1)%len(w)==0: deck=key['D'][:]
    return wire,deck

def inverse(key,wire,source,known):
    deck=key['D'][:]; out=[]; alive=True
    for y in wire:
        if alive:
            x=deck.index(y)
            if x not in key['R']: alive=False; out.append(-1)
            else:
                a=key['R'].index(x); out.append(a); deck=compose(deck,key['U'][a])
        else: out.append(-1)
    eq=out==source
    if alive:
        replay=known if eq else physical(key,out,'ORIGINAL',len(out))[0]
    else: replay=[]
    return dict(letters=out,valid=alive,source_equal=eq,replay=replay)

def least_word(word):
    m=len(word)
    for d in range(1,m+1):
        if m%d==0 and all(word[i]==word[(i+d)%m] for i in range(m)): return d
    raise AssertionError

def actual_period(key,w,rule,ob):
    k=len(w); P=ob['P']; sites=ob['v'][:]
    if rule=='ORIGINAL': return dict(least=ob['least'],E=ob['E'],L=ob['L'],v=sites,candidate_checks=0)
    if rule=='M1':
        prefix=list(range(key['N'])); sites=[]
        for a in w:
            prefix=compose(prefix,key['U'][a]); sites.append(prefix[key['R'][a]])
    lengths={x:len(c) for c in ob['cycles'] for x in c}
    L=1 if rule=='M2' else math.lcm(*(lengths[x] for x in sites)); E=k*L
    candidates=[d for d in range(1,E+1) if E%d==0]; least=None
    for d in candidates:
        h,s=divmod(d,k); valid=True
        for j,x in enumerate(sites):
            z=sites[(j+s)%k]
            y=z if rule=='M2' else power(P,z,(h+(j+s)//k)%lengths[z])
            if x!=y: valid=False; break
        if valid and least is None: least=d
    assert least is not None
    return dict(least=least,E=E,L=L,v=sites,candidate_checks=len(candidates))

def compute(key,w,rule):
    ob=orbit(key,w); count=2*ob['E']; source=(w*(count//len(w)))
    wire,final=physical(key,w,rule,count)
    original,_=physical(key,w,'ORIGINAL',count)
    copy,copyfinal=physical(key,w,rule,count)
    reset,resetfinal=physical(key,w,rule,len(w))
    bad=[i for i,(x,y) in enumerate(zip(wire,original)) if x!=y]
    first=None
    if bad:
        t=bad[0]
        actual_state=physical(key,w,rule,t)[1]
        if rule=='M1': actual_state=compose(actual_state,key['U'][source[t]])
        original_state=physical(key,w,'ORIGINAL',t)[1]
        first=[t,source[t],wire[t],original[t],actual_state,original_state]
    inv=inverse(key,wire,source,original)
    p=least_word(wire)
    return dict(orbit=ob,physical=dict(rule=rule,wire=wire,original=original,final=final,first_failure=first,
        actual_period=actual_period(key,w,rule,ob),failures=len(bad),doubles=sum(x==y for x,y in zip(wire,wire[1:]))),
        inverse=inv,observer=dict(least=p,envelope_return=wire[:ob['E']]==wire[ob['E']:],word_length=count),
        decision=dict(original_valid=not bad and inv['valid'] and inv['source_equal'],period_agrees=p==ob['least']),
        copy=dict(wire=copy,final=copyfinal),reset=dict(initial=key['D'],wire=reset,final=resetfinal))
