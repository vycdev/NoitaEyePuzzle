"""Synthetic known-plaintext recovery for fixed-insertion decks. No external fixtures."""
import hashlib, itertools, json, random
from datetime import datetime, timezone
from pathlib import Path

OUT=Path(__file__).resolve().parent
P=1_000_000_007

def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def save_new(name, obj):
    with (OUT/name).open('x',encoding='utf-8',newline='\n') as f:
        json.dump(obj,f,indent=2); f.write('\n')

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
    labels=sorted(set(range(n))-{cipher_bodies[0][0]}); idx={x:i for i,x in enumerate(labels)}
    equations=[]; rhs=[]; observations={}; events=[]
    for cb,pb in zip(cipher_bodies,plain_bodies):
        _,forms=exprs(cb,n)
        for ch,f in zip(pb,forms):
            if f is None: continue
            a,co=f; events.append((ch,a,co))
            if ch not in observations: observations[ch]=(a,co)
            else:
                a0,co0=observations[ch]; row=[0]*len(labels)
                for x,v in co.items(): row[idx[x]]+=v
                for x,v in co0.items(): row[idx[x]]-=v
                equations.append(row); rhs.append(0)
    piv,basis=gauss(equations,rhs,len(labels)); used=set(ch for body in plain_bodies for ch in body)
    base={'modular_rank':0 if piv is None else len(piv),'nullity':None if basis is None else len(basis),'side_candidate_count':0,'partial_nodes':0,'missing_character_count':len(used-set(observations)),'propagated_assignments':0}
    if piv is None: return {'status':'UNKNOWN','reason':'inconsistent modular equations',**base}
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
    if not candidates: return {'status':'UNKNOWN','reason':'no sign assignment survived',**base}
    nodes=0; propagated=0; pivot=cipher_bodies[0][0]
    def solve(L,key,kk):
        nonlocal nodes,propagated
        if nodes>=node_cap: return None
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
                nodes+=1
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
                nodes+=1
                if nodes>node_cap: return None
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
            nodes+=1
            if nodes>node_cap: return None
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
    return {'status':'UNKNOWN','reason':'all propagated rank branches failed literal replay',**{**base,'partial_nodes':nodes,'propagated_assignments':propagated}}

def main():
    configs=[(7,4,3,[60]*4),(11,6,5,[80]*4),(83,26,41,[98,102,117,101,136,123,118,119]),(83,26,41,[800]*4)]
    menu=[]
    for ci,(n,m,k,lens) in enumerate(configs):
        for rep in range(2): menu.append({'config':ci,'replicate':rep,'seed':2026100740+2*ci+rep,'N':n,'m':m,'k':k,'body_lengths':lens})
    source=Path(__file__)
    save_new('STARTED.json',{'utc':datetime.now(timezone.utc).isoformat(),'source_sha256':digest(source),'scope':'Synthetic known-plaintext only; no external material.','case_menu':menu,'partial_node_cap':200000,
      'method':'Derive repeated-output affine ranks from ciphertext-routed side-bit owners; equal known-character affine ranks yield homogeneous equations in x=2L-1 modulo 1000000007. Enumerate sign nullspace through dimension 17, then propagate known ranks through body-reset slot traces. When a ciphertext symbol is already bound, force the unknown character rank; otherwise branch on the smallest intersected legal-rank frontier. Require side-consistent bindings and exact full-body re-encryption for MATCH.'})
    save_new('EXECUTION.json',{'utc':datetime.now(timezone.utc).isoformat(),'source_sha256':digest(source),'started':True})
    results=[]
    for case in menu:
        rng=random.Random(case['seed']); n,m,k=case['N'],case['m'],case['k']
        deck=list(range(n)); rng.shuffle(deck)
        # Injective character key; include edge ranks and exclude fixed insertion rank among remaining choices.
        pool=[r for r in range(n) if r!=k]; chosen=[0,n-1]
        chosen=list(dict.fromkeys(chosen)); pool=[r for r in pool if r not in chosen]
        chosen += rng.sample(pool,m-len(chosen)); rng.shuffle(chosen)
        chars=[chr(65+i) for i in range(m)]; key=dict(zip(chars,chosen))
        pbs=[]; cbs=[]
        for length in case['body_lengths']:
            plain=[chars[0]]+[rng.choice(chars) for _ in range(length-1)]
            pbs.append(plain); cbs.append(encrypt(deck,k,key,plain))
        ans=recover(cbs,pbs,n)
        results.append({**{q:case[q] for q in ('config','replicate','seed','N','m','k')},'status':ans['status'],'reason':ans.get('reason'),'modular_rank':ans.get('modular_rank'),'nullity':ans.get('nullity'),'side_candidate_count':ans.get('side_candidate_count'),'partial_nodes':ans.get('partial_nodes'),'propagated_assignments':ans.get('propagated_assignments'),'missing_character_count':ans.get('missing_character_count'),
            'plaintext_bodies':[''.join(x) for x in pbs],'ciphertext_bodies':cbs,
            'witness':{q:ans[q] for q in ('rank_map','insertion_rank','initial_deck') if q in ans}})
    counts={s:sum(x['status']==s for x in results) for s in ('MATCH','EXCLUDED','UNKNOWN')}
    save_new('RESULT.json',{'source_sha256':digest(source),'status':'COMPLETE','counts':counts,'attempt_history':[
      {'attempt':1,'status':'FAILED','reason':'symbol universe omitted absent deck labels; execution raised KeyError.'},
      {'attempt':2,'status':'FAILED','reason':'repeated-event coefficient referenced a label outside initial side-bit variable set; execution raised KeyError.'},
      {'attempt':3,'status':'COMPLETE_WITH_LIMITATIONS','reason':'0 matches and 8 UNKNOWN; missing a particular solution for the homogeneous sign system and no full deck witness.'},
      {'attempt':4,'status':'COMPLETE_WITH_LIMITATIONS','reason':'6 matches and 2 UNKNOWN; missing ranks were not completed and arbitrary fill of unbound slots could reject a valid witness.'},
      {'attempt':5,'status':'COMPLETE_WITH_LIMITATIONS','reason':'6 matches and 2 UNKNOWN; exhaustive rank completion reached the 200000 full-map cap on short controls.'}],
      'cases':results,'limitations':['Synthetic results only; no evidence of compatibility with any external cipher.','Known plaintext is required; this does not recover unknown text.','No MATCH is claimed without full literal deck replay.']})
    print(json.dumps({'counts':counts,'cases':len(results)}))

if __name__=='__main__': main()
