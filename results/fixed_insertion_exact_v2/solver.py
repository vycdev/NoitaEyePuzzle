"""Exact finite known-plaintext search for a common-reset fixed-insertion deck.

Requires N>=2 and nonempty aligned bodies with a common first plaintext
character and common first ciphertext label. An injective stationary rank map
is shared by bodies. EXCLUDED applies only when every sign/rank branch is
exhausted. Nullity or node caps return UNKNOWN. MATCH requires literal replay.
"""
import itertools

P=1_000_000_007


def encrypt(deck,k, ranks, plain):
    d=deck[:]; out=[]
    for ch in plain:
        r=ranks[ch]; out.append(d[r]); d.pop(r); d.insert(k,out[-1])
    return out

def exprs(cipher,n):
    """Rank affine forms a + sum b_i L_i; variable labels are initial nonpivot labels."""
    pivot=cipher[0]
    labels=sorted(set(range(n))-{pivot}); owner={x:x for x in labels}; owner[pivot]=None
    last={pivot:0}; forms=[]
    for t,c in enumerate(cipher):
        if t==0: forms.append(None)
        elif c==pivot: forms.append((0,{x:1 for x in labels}))
        elif c in last:
            s=[owner[x] for x,when in last.items() if x!=pivot and x!=c and when>last[c] and owner.get(x) is not None]
            o=owner.get(c)
            if o is None: forms.append(None)
            else:
                coeff={x:1 for x in labels}
                for x in s: coeff[x]-=1
                coeff[o]-=(len(s)+2)
                forms.append((1+len(s),coeff))
        else: forms.append(None)
        old=pivot
        owner[old],owner[c]=owner.get(c),owner.get(old)
        pivot=c; last[c]=t
    return labels,forms

def gauss(A,b,n):
    M=[[(v%P) for v in row]+[rhs%P] for row,rhs in zip(A,b)]
    piv=[]; r=0
    for col in range(n):
        q=next((i for i in range(r,len(M)) if M[i][col]),None)
        if q is None: continue
        M[r],M[q]=M[q],M[r]; z=pow(M[r][col],P-2,P); M[r]=[(v*z)%P for v in M[r]]
        for i in range(len(M)):
            if i!=r and M[i][col]:
                z=M[i][col]; M[i]=[(u-z*v)%P for u,v in zip(M[i],M[r])]
        piv.append(col); r+=1
    if any(not any(row[:n]) and row[n] for row in M): return None,None
    free=[j for j in range(n) if j not in piv]; basis=[]
    for f in free:
        v=[0]*n; v[f]=1
        for i,c in enumerate(piv): v[c]=(-M[i][f])%P
        basis.append(v)
    return piv,basis

def recover(cipher_bodies, plain_bodies, n, node_cap=200000):
    if type(n) is not int or n < 2:
        raise ValueError('N must be an integer at least 2')
    if type(node_cap) is not int or node_cap < 0:
        raise ValueError('node_cap must be a nonnegative integer')
    if not cipher_bodies or len(cipher_bodies) != len(plain_bodies):
        raise ValueError('nonempty aligned body lists are required')
    for cb, pb in zip(cipher_bodies, plain_bodies):
        if not cb or len(cb) != len(pb):
            raise ValueError('bodies must be nonempty with equal cipher/plain lengths')
        if any(type(c) is not int or not 0 <= c < n for c in cb):
            raise ValueError('cipher labels must be integers in range(N)')
        if any(not isinstance(ch, str) or len(ch) != 1 for ch in pb):
            raise ValueError('plaintext must contain individual characters')
    cipher_bodies = [list(body) for body in cipher_bodies]
    plain_bodies = [list(body) for body in plain_bodies]
    if len({cb[0] for cb in cipher_bodies}) != 1 or len({pb[0] for pb in plain_bodies}) != 1:
        raise ValueError('this solver requires a common first cipher label and plaintext character')
    if len({ch for pb in plain_bodies for ch in pb}) > n:
        return {'status':'EXCLUDED','reason':'more used plaintext characters than injective deck ranks'}
    labels=sorted(set(range(n))-{cipher_bodies[0][0]}); idx={x:i for i,x in enumerate(labels)}
    equations=[]; rhs=[]; observations={}; events=[]
    for cb,pb in zip(cipher_bodies,plain_bodies):
        _,forms=exprs(cb,n)
        for ch,f in zip(pb,forms):
            if f is None: continue
            a,co=f
            assert 2*a + sum(co.values()) == n-1, "centered rank constant must agree"
            events.append((ch,a,co))
            if ch not in observations: observations[ch]=(a,co)
            else:
                a0,co0=observations[ch]; row=[0]*len(labels)
                for x,v in co.items(): row[idx[x]]+=v
                for x,v in co0.items(): row[idx[x]]-=v
                equations.append(row); rhs.append(0)
    piv,basis=gauss(equations,rhs,len(labels)); used=set(ch for body in plain_bodies for ch in body)
    base={'modular_rank':0 if piv is None else len(piv),'nullity':None if basis is None else len(basis),'side_candidate_count':0,'partial_nodes':0,'missing_character_count':len(used-set(observations)),'propagated_assignments':0}
    if piv is None: return {'status':'EXCLUDED','reason':'inconsistent modular equations',**base}
    if len(basis)>17: return {'status':'UNKNOWN','reason':'nullity exceeds sign-enumeration cap',**base}
    candidates=[]
    for tail in itertools.product((-1,1),repeat=max(0,len(basis)-1)):
        vals=[1,*tail] if basis else []; x=[0]*len(labels)
        for v,z in zip(basis,vals): x=[(a+z*b)%P for a,b in zip(x,v)]
        for orient in (1,-1):
            xx=[(orient*q)%P for q in x]
            if any(q not in (1,P-1) for q in xx): continue
            L={lab:(1 if q==1 else 0) for lab,q in zip(labels,xx)}; kk=sum(L.values()); exact={}; valid=True
            for ch,a,co in events:
                rank=a+sum(v*L[vlabel] for vlabel,v in co.items())
                if not 0<=rank<n or (ch in exact and exact[ch]!=rank): valid=False; break
                exact[ch]=rank
            if valid and len(set(exact.values()))==len(exact): candidates.append((L,exact,kk))
    base['side_candidate_count']=len(candidates)
    if not candidates: return {'status':'EXCLUDED','reason':'complete modular sign enumeration has no valid integer rank assignment',**base}
    nodes=0; propagated=0; pivot=cipher_bodies[0][0]
    def solve(L,key,kk):
        nonlocal nodes,propagated
        if nodes>=node_cap: return None
        nodes+=1
        # Propagate each body to its first unresolved (character,ciphertext) frontier.
        bindings={kk:pivot}; reverse={pivot:kk}; states=[]
        for cb,pb in zip(cipher_bodies,plain_bodies): states.append({'slots':list(range(n)),'pos':1,'cb':cb,'pb':pb})
        frontier=[]; progress=True
        while progress:
            progress=False; frontier=[]
            for st in states:
                slots=st['slots']; pos=st['pos']; cb=st['cb']; pb=st['pb']
                while pos<len(cb):
                    c,ch=cb[pos],pb[pos]
                    if ch not in key:
                        if c in reverse:
                            r=slots.index(reverse[c]); usedby=next((q for q,v in key.items() if v==r),None)
                            if usedby is not None and usedby!=ch: return False
                            key[ch]=r; propagated+=1
                        else:
                            frontier.append((ch,c,slots[:])); break
                    r=key[ch]; sid=slots[r]
                    if sid!=kk and L.get(c,0)!=(1 if sid<kk else 0): return False
                    if (sid in bindings and bindings[sid]!=c) or (c in reverse and reverse[c]!=sid): return False
                    if sid not in bindings: bindings[sid]=c; reverse[c]=sid; propagated+=1
                    card=slots.pop(r); slots.insert(kk,card); pos+=1; progress=True
                st['pos']=pos
        # Frontiers blocked by unknown characters and unknown symbols can now drive rank choices.
        if not frontier:
            missing=sorted(used-set(key))
            if missing:
                ch=missing[0]; avail=[r for r in range(n) if r not in key.values()]
                if not avail: return False
                domains=[]
                for fch,c,slots in frontier:
                    if fch==ch:
                        domains.append([r for r in avail if (sid:=slots[r]) not in bindings or bindings[sid]==c])
                if domains: avail=sorted(set(avail).intersection(*map(set,domains)))
                choices=avail
            else:
                # Complete any unused rank slots only for chars absent from the suffix, then verify literal encryption.
                post_bind=dict(bindings); post_rev=dict(reverse)
                for side in (1,0):
                    ss=[i for i in range(n) if i not in post_bind and ((i<kk)==(side==1))]
                    ls=[v for v in range(n) if v not in post_rev and L.get(v,0)==side]
                    if len(ss)!=len(ls): return False
                    for sid,lab in zip(ss,sorted(ls)): post_bind[sid]=lab; post_rev[lab]=sid
                post=[post_bind[i] for i in range(n)]; pre=post[:]; pre.pop(kk)
                first=plain_bodies[0][0]
                missing_r=[r for r in range(n) if r not in key.values()]
                if first in key: first_ranks=[key[first]]
                else: first_ranks=missing_r
                for r0 in first_ranks:
                    fullkey=dict(key)
                    if first not in fullkey: fullkey[first]=r0
                    if len(set(fullkey.values()))!=len(fullkey): continue
                    trial=pre[:]; trial.insert(r0,pivot)
                    if all(encrypt(trial,kk,fullkey,pb)==cb for pb,cb in zip(plain_bodies,cipher_bodies)):
                        return {'rank_map':fullkey,'insertion_rank':kk,'initial_deck':trial}
                return False
            if not choices: return False
            for r in choices:
                child=dict(key); child[ch]=r
                got=solve(L,child,kk)
                if got is None: return None
                if got: return got
            return False
        # Intersect legal rank domains for the unresolved frontier character, then branch smallest domain first.
        bychar={}
        for ch,c,slots in frontier:
            avail=[r for r in range(n) if r not in key.values()]
            avail=[r for r in avail if ((slots[r]==kk) or L.get(c,0)==(1 if slots[r]<kk else 0)) and (slots[r] not in bindings or bindings[slots[r]]==c)]
            bychar.setdefault(ch,[]).append(set(avail))
        if not bychar: return False
        ch=min(bychar,key=lambda x:len(set.intersection(*bychar[x])))
        choices=sorted(set.intersection(*bychar[ch]))
        if not choices: return False
        for r in choices:
            child=dict(key); child[ch]=r
            got=solve(L,child,kk)
            if got is None: return None
            if got: return got
        return False
    for L,ranks,kk in candidates:
        answer=solve(L,dict(ranks),kk)
        if answer:
            return {'status':'MATCH',**answer,**{**base,'partial_nodes':nodes,'propagated_assignments':propagated}}
        if answer is None: return {'status':'UNKNOWN','reason':'partial rank-assignment node cap reached','node_cap':node_cap,**{**base,'partial_nodes':nodes,'propagated_assignments':propagated}}
    return {'status':'EXCLUDED','reason':'all side and rank branches exhausted without a full witness',**{**base,'partial_nodes':nodes,'propagated_assignments':propagated}}
