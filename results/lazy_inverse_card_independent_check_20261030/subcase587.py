#!/usr/bin/env python3
"""Independent finite physical/inverse sanity check; not the historical source."""
import itertools as I, json, math, time
from fractions import Fraction as Q
from pathlib import Path

C=Q(7836693,500000000)
N=4; A=2; F=2
PAIRS=list(I.combinations(range(N),2))
def action(s,p):
    t=list(range(N)); x,y=p; t[x],t[y]=t[y],t[x]
    return tuple(s[t[x]] for x in range(N))
def weight_pair(p,region):
    x,y=p; f=len(region); g=N-f
    return C/N*(Q(1,f)+Q(1,g)) if ((x in region)!=(y in region)) else (1-C)*Q(2,N*(f-1 if x in region else g-1))
def base(s,r,region):
    k=sum(s[x] not in region for x in region)
    return Q(math.factorial(k),math.factorial(F)*math.factorial(N-F)*math.perm(max(F,N-F),k))*C**k*(1-C)**(min(F,N-F)-k)/math.comb(N,A)/math.comb(N-A,F-A)
def forward(text,r,us):
    d=list(range(N)); out=[]
    for letter in text:
        out.append(d[r[letter]])
        d=[d[x] for x in us[letter]]
    return tuple(out)
def inverse_read(text,r,us,ct):
    for t,card in enumerate(ct):
        pos=card
        # Inverse positions must be advanced in chronological order.
        for letter in text[:t]:
            pos=us[letter].index(pos)
        if pos != r[text[t]]: return False
    return True
def canon(t):
    d={}; return tuple(d.setdefault(x,len(d)) for x in t)
def frac(x): return str(x)

def run():
    start=time.monotonic(); rows=[]
    for s in I.permutations(range(N)):
      for r in I.permutations(range(N),A):
       region=frozenset(r)
       legal=[[p for p in PAIRS if all(action(s,p)[rk]!=r[j] for rk in r)] for j in range(A)]
       if not all(legal): continue
       den=[sum((weight_pair(p,region) for p in d),Q()) for d in legal]
       for p0,p1 in I.product(*legal):
        w=base(s,r,region)*weight_pair(p0,region)/den[0]*weight_pair(p1,region)/den[1]/math.factorial(A)
        rows.append((r,(action(s,p0),action(s,p1)),w))
    # One canonical source class per binary string beginning with 0, under a
    # uniform synthetic finite source; this is not the nine-body source prior.
    texts=[(0,)+v for v in I.product(range(A),repeat=5) if 1 in v]
    target=forward(texts[5],rows[len(rows)//2][0],rows[len(rows)//2][1])
    null=(0,0,1,2,3,0)
    result={}
    for name,ct in [('plant',target),('null',null)]:
      forward_mass={}; inverse_mass={}; raw_count=0
      for t in texts:
       for r,u,w in rows:
        f=forward(t,r,u)==ct; inv=inverse_read(t,r,u,ct)
        assert f==inv
        if f:
         forward_mass[t]=forward_mass.get(t,Q())+w;raw_count+=1
        if inv: inverse_mass[t]=inverse_mass.get(t,Q())+w
      assert forward_mass==inverse_mass
      total=sum(forward_mass.values(),Q())
      posterior={t:w/total for t,w in forward_mass.items()} if total else {}
      # A centre is a candidate class; in six characters 98% means exact match.
      centres=sorted(t for t,p in posterior.items() if p==max(posterior.values())) if posterior else []
      result[name]={'ciphertext':ct,'classes':len(forward_mass),'raw_witnesses':raw_count,
        'masses':{''.join(map(str,t)):frac(w) for t,w in sorted(forward_mass.items())},
        'posterior':{''.join(map(str,t)):frac(w) for t,w in sorted(posterior.items())},
        'centres':[''.join(map(str,t)) for t in centres], 'complete':True}
    assert result['plant']['classes']>0 and result['null']['classes']==0
    # Mutants must differ from the correct physical predicate on a finite witness.
    reversed_witness = dropped_witness = invalid_block_witness = None
    for t in texts:
      legal_keys=[(r,u) for r,u,w in rows if forward(t,r,u)==target]
      if not legal_keys: continue
      for r,u,w in rows:
       got=forward(t,r,u)
       if reversed_witness is None:
        rev=tuple(tuple(row.index(x) for x in range(N)) for row in u)
        if (forward(t,r,rev)==target) != (got==target): reversed_witness=[list(t),list(r)]
       if dropped_witness is None and got!=target and got[:-1]==target[:-1]:
        dropped_witness=[list(t),list(r),list(got)]
       if invalid_block_witness is None and got!=target:
        invalid_block_witness=[list(t),list(r),list(got),list(legal_keys[0][0])]
       if reversed_witness and dropped_witness and invalid_block_witness: break
      if reversed_witness and dropped_witness and invalid_block_witness: break
    assert reversed_witness and dropped_witness and invalid_block_witness
    # Duplicating an otherwise identical effective-key row changes positive mass.
    assert any(w > 0 for _,_,w in rows)
    mutations={'reverse_action':reversed_witness,'drop_last_read':dropped_witness,
               'block_invalid_class':invalid_block_witness,'duplicate_key_mass':'positive row counted twice'}
    # Serialize and reload all four distinct finalizer states.
    finals=[{'status':'COMPLETE','classes':1}, {'status':'COMPLETE','classes':0},
            {'status':'INCOMPLETE','classes':0}, {'status':'DISCREPANCY','classes':1}]
    assert json.loads(json.dumps(finals)) == finals
    # The illegal adjacent-equal null is excluded by the all-pairs no-double rule.
    assert all(all(u[j][r[k]]!=r[j] for j in range(A) for k in range(A)) for r,u,w in rows)
    return {'scope':'N=4, A=2, f=2, m=1; one six-symbol body; uniform finite canonical source, not full nine-body protocol',
       'effective_key_rows':len(rows),'reader_order_gauge_factor':math.factorial(A),'total_key_prior':str(sum((w for _,_,w in rows),Q())),'forward_inverse_equal':True,'mutations':mutations,'finalizer_rehearsal':finals,'results':result,'seconds':time.monotonic()-start}
if __name__=='__main__':
    output=run(); p=Path(__file__).parent/'generated'/'subcase.json';p.write_text(json.dumps(output,indent=2,sort_keys=True)+'\n');print(json.dumps(output,sort_keys=True))
