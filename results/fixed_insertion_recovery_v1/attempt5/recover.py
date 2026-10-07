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

def recover(cipher_bodies, plain_bodies, n, completion_cap=200000):
    labels=sorted(set(range(n))-{cipher_bodies[0][0]}); idx={x:i for i,x in enumerate(labels)}
    equations=[]; rhs=[]; observations={}; events=[]
    for cb,pb in zip(cipher_bodies,plain_bodies):
        _,forms=exprs(cb,n)
        for ch,f in zip(pb,forms):
            if f is None: continue
            a,co=f; events.append((ch,a,co))
            if ch not in observations:
                observations[ch]=(a,co)
            else:
                a0,co0=observations[ch]; row=[0]*len(labels)
                for x,v in co.items(): row[idx[x]]+=v
                for x,v in co0.items(): row[idx[x]]-=v
                equations.append(row); rhs.append(0)
    piv,basis=gauss(equations,rhs,len(labels))
    used=set(ch for body in plain_bodies for ch in body)
    base={'modular_rank':0 if piv is None else len(piv),'nullity':None if basis is None else len(basis),'side_candidate_count':0,'completion_tries':0,'missing_character_count':len(used-set(observations))}
    if piv is None: return {'status':'UNKNOWN','reason':'inconsistent modular equations',**base}
    if len(basis)>17: return {'status':'UNKNOWN','reason':'nullity exceeds sign-enumeration cap',**base}
    candidates=[]
    for tail in itertools.product((-1,1),repeat=max(0,len(basis)-1)):
        vals=[1,*tail] if basis else []
        x=[0]*len(labels)
        for v,z in zip(basis,vals): x=[(a+z*b)%P for a,b in zip(x,v)]
        for orient in (1,-1):
            xx=[(orient*q)%P for q in x]
            if any(q not in (1,P-1) for q in xx): continue
            L={lab:(1 if q==1 else 0) for lab,q in zip(labels,xx)}; kk=sum(L.values())
            exact={}; valid=True
            for ch,a,co in events:
                rank=a+sum(v*L[vlabel] for vlabel,v in co.items())
                if not 0<=rank<n or (ch in exact and exact[ch]!=rank): valid=False; break
                exact[ch]=rank
            if valid and len(set(exact.values()))==len(exact): candidates.append((L,exact,kk))
    base['side_candidate_count']=len(candidates)
    if not candidates: return {'status':'UNKNOWN','reason':'no sign assignment survived',**base}
    tries=0; pivot=cipher_bodies[0][0]
    for L,ranks,kk in candidates:
        missing=sorted(used-set(ranks)); available=[r for r in range(n) if r not in ranks.values()]
        if len(missing)>len(available): continue
        for completion in itertools.permutations(available,len(missing)):
            if tries>=completion_cap: return {'status':'UNKNOWN','reason':'rank completion cap reached','completion_cap':completion_cap,**{**base,'completion_tries':tries}}
            tries+=1; key=dict(ranks); key.update(zip(missing,completion))
            if len(set(key.values()))!=len(key): continue
            bindings={kk:pivot}; reverse={pivot:kk}; consistent=True
            for cb,pb in zip(cipher_bodies,plain_bodies):
                slots=list(range(n)); local={kk:pivot}; rev={pivot:kk}
                for c,ch in zip(cb[1:],pb[1:]):
                    sid=slots[key[ch]]
                    if sid!=kk and L.get(c,0)!=(1 if sid<kk else 0): consistent=False; break
                    if (sid in local and local[sid]!=c) or (c in rev and rev[c]!=sid): consistent=False; break
                    local[sid]=c; rev[c]=sid
                    card=slots.pop(key[ch]); slots.insert(kk,card)
                if not consistent: break
                for sid,label in local.items():
                    if sid!=kk and L.get(label,0)!=(1 if sid<kk else 0): consistent=False; break
                    if (sid in bindings and bindings[sid]!=label) or (label in reverse and reverse[label]!=sid): consistent=False; break
                    bindings[sid]=label; reverse[label]=sid
                if not consistent: break
            if not consistent: continue
            for side in (1,0):
                slots=[i for i in range(n) if i not in bindings and ((i<kk)==(side==1))]
                labels_left=[lab for lab in range(n) if lab not in reverse and L.get(lab,0)==side]
                if len(slots)!=len(labels_left): consistent=False; break
                for sid,lab in zip(slots,sorted(labels_left)): bindings[sid]=lab; reverse[lab]=sid
            if not consistent: continue
            post=[bindings[i] for i in range(n)]; pre=post[:]
            pre.pop(kk); pre.insert(key[plain_bodies[0][0]],pivot)
            if all(encrypt(pre,kk,key,pb)==cb for pb,cb in zip(plain_bodies,cipher_bodies)):
                return {'status':'MATCH','rank_map':key,'insertion_rank':kk,'initial_deck':pre,**{**base,'completion_tries':tries}}
    return {'status':'UNKNOWN','reason':'all bounded rank completions failed full replay',**{**base,'completion_tries':tries}}

def main():
    configs=[(7,4,3,[60]*4),(11,6,5,[80]*4),(83,26,41,[98,102,117,101,136,123,118,119]),(83,26,41,[800]*4)]
    menu=[]
    for ci,(n,m,k,lens) in enumerate(configs):
        for rep in range(2): menu.append({'config':ci,'replicate':rep,'seed':2026100740+2*ci+rep,'N':n,'m':m,'k':k,'body_lengths':lens})
    source=Path(__file__)
    save_new('STARTED.json',{'utc':datetime.now(timezone.utc).isoformat(),'source_sha256':digest(source),'scope':'Synthetic known-plaintext only; no external material.','case_menu':menu,'completion_cap':200000,
      'method':'Derive repeated-output affine ranks from ciphertext-routed side-bit owners; equal plaintext characters yield homogeneous equations in x=2L-1 modulo 1000000007. Enumerate sign nullspace only through dimension 17, then bounded injective completions for used characters without repeat events; require side-consistent slot binding and exact full-deck replay for MATCH.'})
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
        results.append({**{q:case[q] for q in ('config','replicate','seed','N','m','k')},'status':ans['status'],'reason':ans.get('reason'),'modular_rank':ans.get('modular_rank'),'nullity':ans.get('nullity'),'side_candidate_count':ans.get('side_candidate_count'),'completion_tries':ans.get('completion_tries'),'missing_character_count':ans.get('missing_character_count'),
            'plaintext_bodies':[''.join(x) for x in pbs],'ciphertext_bodies':cbs,
            'witness':{q:ans[q] for q in ('rank_map','insertion_rank','initial_deck') if q in ans}})
    counts={s:sum(x['status']==s for x in results) for s in ('MATCH','EXCLUDED','UNKNOWN')}
    save_new('RESULT.json',{'source_sha256':digest(source),'status':'COMPLETE','counts':counts,'attempt_history':[
      {'attempt':1,'status':'FAILED','reason':'symbol universe omitted absent deck labels; execution raised KeyError.'},
      {'attempt':2,'status':'FAILED','reason':'repeated-event coefficient referenced a label outside initial side-bit variable set; execution raised KeyError.'},
      {'attempt':3,'status':'COMPLETE_WITH_LIMITATIONS','reason':'6 matches and 2 UNKNOWN because missing plaintext rank events were not completed; earlier version also lacked bounded completion.'},
      {'attempt':4,'status':'COMPLETE_WITH_LIMITATIONS','reason':'6 matches and 2 UNKNOWN on missing-rank characters; arbitrary fill of unbound post-first slots could also reject a valid witness.'}],
      'cases':results,'limitations':['Synthetic results only; no evidence of compatibility with any external cipher.','Known plaintext is required; this does not recover unknown text.','No MATCH is claimed without full literal deck replay.']})
    print(json.dumps({'counts':counts,'cases':len(results)}))

if __name__=='__main__': main()
