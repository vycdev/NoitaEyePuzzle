from itertools import product, permutations
import json

def step(z,q,n): return ((q-z if z<=q else z)+1)%n

def rows(cipher):
    occ={}
    for i,x in enumerate(cipher): occ.setdefault(x,[]).append(i)
    return [(x,s,t,tuple(cipher[s+1:t])) for x,ps in occ.items() for s,t in zip(ps,ps[1:])]

def common_key_ok(cipher,key,n):
    for x,s,t,mid in rows(cipher):
        z=1
        for y in mid:
            q=key[y]
            if q==z: return False
            z=step(z,q,n)
        if key[x]!=z: return False
    return True

def path_local_ok(cipher,n):
    for x,s,t,mid in rows(cipher):
        for vals in product([q for q in range(n) if q!=1],repeat=len(mid)+1):
            z=1; good=True
            for q in vals[:-1]:
                if q==z: good=False; break
                z=step(z,q,n)
            if good and vals[-1]==z: break
        else: return False
    return True

def enc(actions,deck,n):
    d=list(deck); out=[]
    for i,p in enumerate(actions):
        if i and p==1: return None
        out.append(d[p]); d[:p+1]=reversed(d[:p+1]); d=[d[-1]]+d[:-1]
    return out

def search_negative():
    checked=0
    for n in (3,4):
      for alpha in (2,3):
       if alpha>n: continue
       for length in range(3,7):
        for seq in product(range(alpha),repeat=length):
         if any(seq[i]==seq[i-1] for i in range(1,length)): continue
         checked+=1
         if path_local_ok(seq,n) and not any(common_key_ok(seq,k,n) for k in product(range(n),repeat=alpha)):
          return {"N":n,"cipher_alphabet":alpha,"cipher":list(seq),"independent_path_rows":"all feasible","common_key_maps":"none","enumerated_words":checked}
    return None

def run():
    positive=0; pos_cases=[]
    # Literal physical positives: common bijective label->rank key induced by initial deck.
    for n in (3,4):
      for deck in permutations(range(n)):
       key=[deck.index(x) for x in range(n)]
       for actions in product(range(n),repeat=5):
        ct=enc(actions,deck,n)
        if ct is None: continue
        if len(ct)>1 and any(ct[i]==ct[i-1] for i in range(1,len(ct))): continue
        positive+=1
        if not common_key_ok(ct,key,n): raise RuntimeError({"cipher":ct,"key":key,"deck":deck})
      pos_cases.append({"N":n,"deck_permutations":len(list(permutations(range(n)))),"literal_positive_count_cumulative":positive})
    neg=search_negative()
    if not neg: raise RuntimeError("no negative found")
    return {"status":"PASS","physical_positive_encryptions_path_feasible":positive,"positive_summary":pos_cases,"discriminating_negative":neg,"interpretation":"Common-key return-path CSP is sound and rejects at least one word surviving independent per-path feasibility. Feasible CSP remains only necessary, not a deck/key witness."}

if __name__=='__main__': print(json.dumps(run(),indent=2))
