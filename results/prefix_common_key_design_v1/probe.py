from itertools import product, permutations
import json
from pathlib import Path


def step(z,q,n):
    return ((q-z if z<=q else z)+1)%n

def path_constraints(cipher,n):
    rows=[]
    by={}
    for i,x in enumerate(cipher): by.setdefault(x,[]).append(i)
    for x,occ in by.items():
        for s,t in zip(occ,occ[1:]):
            # State after the event emitting target x at s is physical position 1.
            rows.append((x,s,t,tuple(cipher[s+1:t])))
    return rows

def key_path_ok(cipher,key,n):
    for x,s,t,mid in path_constraints(cipher,n):
        z=1
        for y in mid:
            q=key[y]
            if q==z: return False
            z=step(z,q,n)
        if key[x]!=z: return False
    return True

def relaxed_occurrence_ok(cipher,n):
    # Exhaustive independent rank choices at each nonfirst event, preserving exact target paths.
    rows=path_constraints(cipher,n)
    choices=range(n)
    def row_ok(row):
        x,s,t,mid=row
        # First event at s has no rank restriction; later events omit rank 1 under no-adjacent-repeat condition.
        domains=[choices if s==0 else [q for q in choices if q!=1]]
        domains += [[q for q in choices if q!=1] for _ in mid]
        domains += [[q for q in choices if q!=1] for _ in [x]]
        for vals in product(*domains):
            z=1
            good=True
            for q in vals[1:-1]:
                if q==z: good=False; break
                z=step(z,q,n)
            if good and vals[-1]==z: return True
        return False
    return all(row_ok(r) for r in rows)

def encrypt(cipher_labels,key,deck,n):
    d=list(deck); out=[]
    for i,x in enumerate(cipher_labels):
        p=key[x]
        if i and p==1: return None
        out.append(d[p])
        d[:p+1]=reversed(d[:p+1]); d=[d[-1]]+d[:-1]
    return out

def mappings(alpha,n):
    return product(range(n),repeat=alpha)

def check_case(seq,n,alpha):
    feasible=[]
    for key in mappings(alpha,n):
        if key_path_ok(seq,key,n): feasible.append(key)
    return feasible

def run():
    summary=[]; found=None; positives=0; words=0; literalchecks=0
    for n in (3,4):
      for alpha in (2,3):
       if alpha>n: continue
       for length in range(3,7):
        for seq in product(range(alpha),repeat=length):
         if any(seq[i]==seq[i-1] for i in range(1,length)): continue
         words+=1
         relaxed=relaxed_occurrence_ok(seq,n)
         if not relaxed: continue
         feasible=check_case(seq,n,alpha)
         if not feasible and found is None:
             found={"N":n,"alphabet":alpha,"cipher":list(seq),"local_occurrence_relaxation":"feasible","shared_key_path_csp":"infeasible"}
         # Verify every physical encryption allowed by same-alphabet labels and key appears path-feasible.
         for key in mappings(alpha,n):
          for deck in permutations(range(n)):
           ct=encrypt(seq,key,deck,n)
           if ct is None: continue
           positives+=1
           if not key_path_ok(seq,key,n): raise RuntimeError((seq,key,deck))
           literalchecks+=1
    if found is None: raise RuntimeError("No discriminating negative found")
    result={"status":"PASS","eligible_cipher_words_examined":words,"physical_positive_encryptions_checked":literalchecks,"found_negative":found,"claim":"A real shared stationary key cannot violate the common-key path CSP. The negative demonstrates strictly stronger rejection than independent occurrence path feasibility, not a whole-deck exclusion on any real corpus."}
    return result

if __name__=='__main__':
    print(json.dumps(run(),indent=2))
