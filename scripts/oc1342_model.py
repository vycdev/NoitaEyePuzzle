#!/usr/bin/env python3
"""Exact L1249 puzzle feasibility using sparse permutation arrays.

No language score, guessed plaintext completion, or Eye input loader.
"""
import itertools
import json
import random
import time

def trans(v, u, w):
    return w if v == u else u if v == w else v

def move(tape, n):
    u,v,w,z=tape
    # Physical swaps first (u,v), then (w,z): pull map is S_uv o S_wz.
    return [trans(trans(r,w,z),u,v) for r in range(n)]

def legal(key, n, a):
    q,rs,ts=key['q'],key['readers'],key['tapes']
    if sorted(q)!=list(range(n)) or len(rs)!=a or len(set(rs))!=a:return False
    if any(not 0<=r<n for r in rs) or len(ts)!=a:return False
    if any(len(t)!=4 or any(not 0<=r<n for r in t) or t[0]>=t[1] or t[2]>=t[3] for t in ts):return False
    if move(ts[0],n)!=list(range(n)):return False
    return all((move(ts[x],n)[r]+1)%n != rs[x] for x in range(a) for r in rs)

def encrypt(rows,key,n):
    out=[]
    for text in rows:
        deck=key['q'][:];ct=[]
        for x in text:
            ct.append(deck[key['readers'][x]])
            deck=deck[1:]+deck[:1]
            u,v,w,z=key['tapes'][x]
            deck[u],deck[v]=deck[v],deck[u]
            deck[w],deck[z]=deck[z],deck[w]
        out.append(ct)
    return out

def pull_encrypt(rows,key,n):
    """Independent table composition, rather than physical swapping."""
    maps=[[(v+1)%n for v in move(t,n)] for t in key['tapes']]
    out=[]
    for text in rows:
        deck=key['q'][:];ct=[]
        for x in text:
            ct.append(deck[key['readers'][x]])
            deck=[deck[r] for r in maps[x]]
        out.append(ct)
    return out

def sample_key(n,a,seed):
    rng=random.Random(seed)
    # An independent reader bank with gaps >=2 makes identity legal.
    assert n>=2*a
    rs=list(range(0,2*a,2));rng.shuffle(rs)
    shift=rs[0];rs=[(r-shift)%n for r in rs]
    q=list(range(n));rng.shuffle(q);tapes=[];tries=[]
    for x in range(a):
        count=0
        while True:
            count+=1
            if x==0 or rng.randrange(4)==0:t=[0,1,0,1]
            else:
                u,v=sorted(rng.sample(range(n),2));w,z=sorted(rng.sample(range(n),2));t=[u,v,w,z]
            p=move(t,n)
            if all((p[r]+1)%n !=rs[x] for r in rs):break
        tapes.append(t);tries.append(count)
    key=dict(q=q,readers=rs,tapes=tapes)
    assert legal(key,n,a)
    return key

def build(packet):
    import z3 as z
    n,a=packet['n'],packet['a']
    z.set_param('parallel.enable',False)
    s=z.Solver();s.set(threads=1,random_seed=1342,timeout=int(packet.get('cap',30)*1000))
    rs=[z.Int('r'+str(x)) for x in range(a)]
    ts=[[z.Int('t%d_%d'%(x,k)) for k in range(4)] for x in range(a)]
    for r in rs:s.add(r>=0,r<n)
    s.add(z.Distinct(rs),rs[0]==0)
    for x,(u,v,w,zz) in enumerate(ts):
        s.add(u>=0,u<v,v<n,w>=0,w<zz,zz<n)
        if x==0:s.add(u==0,v==1,w==0,zz==1)
    def sw(r,u,v):return z.If(r==u,v,z.If(r==v,u,r))
    for x,(u,v,w,zz) in enumerate(ts):
        for r in rs:
            t=sw(sw(r,w,zz),u,v)
            # T(r)+1 reduced modulo n, avoiding nonlinear arithmetic.
            f=z.If(t==n-1,0,t+1)
            s.add(f!=rs[x])
    q=z.Array('q',z.IntSort(),z.IntSort())
    qv=[z.Select(q,i) for i in range(n)]
    for v in qv:s.add(v>=0,v<n)
    s.add(z.Distinct(qv))
    def choose(xs,x):
        if isinstance(x,int):return xs[x]
        r=xs[-1]
        for i in range(len(xs)-2,-1,-1):r=z.If(x==i,xs[i],r)
        return r
    def plus(r,t):
        t%=n
        return r if t==0 else z.If(r>=n-t,r+t-n,r+t)
    texts=[]
    for b,(ct,crib) in enumerate(zip(packet['ciphertext'],packet['crib'])):
        assert len(ct)==len(crib)
        h=q;text=[]
        for t,(y,x) in enumerate(zip(ct,crib)):
            if x is None:
                x=z.Int('x%d_%d'%(b,t));s.add(x>=0,x<a)
            text.append(x)
            r=choose(rs,x)
            s.add(z.Select(h,plus(r,t))==y)
            if t+1<len(ct):
                u,v,w,zz=[plus(choose([row[k] for row in ts],x),t+1) for k in range(4)]
                h1=z.Store(z.Store(h,u,z.Select(h,v)),v,z.Select(h,u))
                h2=z.Store(z.Store(h1,w,z.Select(h1,zz)),zz,z.Select(h1,w))
                nxt=z.Array('h%d_%d'%(b,t+1),z.IntSort(),z.IntSort())
                s.add(nxt==h2);h=nxt
        texts.append(text)
    if 'fixed_key' in packet:
        key=packet['fixed_key'];assert legal(key,n,a)
        for r,v in zip(rs,key['readers']):s.add(r==v)
        for tv,vals in zip(ts,key['tapes']):
            for v,real in zip(tv,vals):s.add(v==real)
        for v,real in zip(qv,key['q']):s.add(v==real)
    return s,(rs,ts,qv,texts)

def solve(packet):
    import z3 as z
    begin=time.monotonic();s,(rs,ts,qv,texts)=build(packet)
    built=time.monotonic()-begin
    s.set(timeout=max(1,int((packet.get('cap',30)-built-.5)*1000)))
    r=s.check()
    out=dict(status='FEASIBLE' if r==z.sat else 'REJECTED' if r==z.unsat else 'CAPPED',build_seconds=built,seconds=time.monotonic()-begin)
    if r==z.unknown:out['reason']=s.reason_unknown()
    if r==z.sat:
        m=s.model()
        def val(v):return v if isinstance(v,int) else m.eval(v,model_completion=True).as_long()
        key=dict(q=list(map(val,qv)),readers=list(map(val,rs)),tapes=[list(map(val,t)) for t in ts])
        text=[list(map(val,t)) for t in texts]
        assert legal(key,packet['n'],packet['a'])
        assert encrypt(text,key,packet['n'])==packet['ciphertext']==pull_encrypt(text,key,packet['n'])
        assert all(x is None or x==v for row,pt in zip(packet['crib'],text) for x,v in zip(row,pt))
        out.update(witness_checked=True,key=key,plaintext=text)
    return out

def brute(packet):
    """Tiny independent exhaustive legal permutation/reader/naming census."""
    n,a=packet['n'],packet['a'];assert n<=5 and a==2
    perms=[]
    for p in itertools.permutations(range(n)):
        unseen=set(range(n));cycles=0
        while unseen:
            cur=next(iter(unseen));cycles+=1
            while cur in unseen:unseen.remove(cur);cur=p[cur]
        if n-cycles in (0,2):perms.append(p)
    possible=0
    for r1 in range(1,n):
        rs=[0,r1]
        if any((r+1)%n==0 for r in rs):continue
        for p in perms:
            if any((p[r]+1)%n==r1 for r in rs):continue
            for q in itertools.permutations(range(n)):
                rows=[]
                for crib in packet['crib']:
                    choices=[[x] if x is not None else range(a) for x in crib]
                    rows.append(itertools.product(*choices))
                for pt in itertools.product(*rows):
                    matches=True
                    for ct,text in zip(packet['ciphertext'],pt):
                        deck=list(q)
                        for y,x in zip(ct,text):
                            if deck[rs[x]]!=y:matches=False;break
                            pp=list(range(n)) if x==0 else p
                            deck=[deck[(v+1)%n] for v in pp]
                        if not matches:break
                    if matches:return True
    return False

if __name__=='__main__':
    import sys
    from pathlib import Path
    packet=json.loads(Path(sys.argv[1]).read_text())
    Path(sys.argv[2]).write_text(json.dumps(solve(packet))+'\n')
