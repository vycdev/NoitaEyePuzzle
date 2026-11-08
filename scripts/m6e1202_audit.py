"""Exhaust complete legal reduced puzzle keys, including cell49 and reflections.

Reduced key space: two active A27 letters {0,26}, all 6^2 tau values,
fixed remaining tau, fixed naming, P13/k0/e1, identity/reflected (u,c).
No plaintext cribs. These are exhaustive finite controls, not a global
identifiability theorem for the full M1-6 family.
"""
from m6e1202_selector import *
def decode(k,sigma,ct):
 inv={g:x for x,g in enumerate(sigma)};pt=[]
 for b,row in enumerate(ct):
  body=[]
  for t,g in enumerate(row):
   base=t if t<49 else t-ALIGN[b]+k['offsets'][b];j=(base+(k['tau'][body[-1]]if t else 0))%13
   table=T(13,0,k['multiplier'],1,k['shift'],b,t>=49,j);aa=[a for a in(0,26)if table[a]==inv[g]]
   if not aa:return None
   assert len(aa)==1;body.append(aa[0])
  pt.append(body)
 return pt
def main():
 rows=[];allsets=[]
 for z in range(12):
  rng=random.Random(1202100100+z);cfg=config(6);n=51 if z>=6 else 3+z%3
  pt=[[rng.choice((0,26))for _ in range(n)]for b in range(2)];tau=[0]*27;tau[0]=rng.randrange(6);tau[26]=rng.randrange(6)
  k=dict(period=13,rank=0,multiplier=1,power=1,shift=0,offsets=[0]*9,tau=tau);sigma=list(range(83));rng.shuffle(sigma);ct=encode(cfg,k,sigma,pt)
  complete=[]
  for u,c in((1,0),(82,28)):
   for a,b in itertools.product(range(6),repeat=2):
    tt=[0]*27;tt[0]=a;tt[26]=b;kk=k|dict(multiplier=u,shift=c,tau=tt);q=decode(kk,sigma,ct)
    if q is not None:
     assert replay(cfg,kk,sigma,q)==ct;complete.append(dict(mechanic=[u,c],active_tau=[a,b],tokens=q))
  # Exact local equivalence: a tau entry never read by a body predecessor
  # may change freely; unused naming completions are already fixed here.
  covered=0;local=0
  for q in complete:
   expected=pt if q['mechanic'][0]==1 else [[26-a for a in rr]for rr in pt]
   if q['tokens']==expected:
    read_letters={a for rr in q['tokens']for a in rr[:-1]}
    target=tau if q['mechanic'][0]==1 else tau[::-1]
    assert all(q['active_tau'][int(a==26)]==target[a]for a in read_letters)
    covered+=1;local+=any(q['active_tau'][int(a==26)]!=target[a]for a in(0,26))
  assert covered==len(complete)and len(complete)>=2,('UNCOVERED_REDUCED_EQUIVALENCE',z,complete)
  allsets.append(dict(case=z,keyset=complete,planted_tokens=pt));rows.append(dict(case=z,cells=2*n,crosses49=n>49,candidate_keys=72,complete_legal_keys=len(complete),identity_reflection_local_covered=covered,unused_tau_variants=local))
 write(G/'outputs/reduced_keysets.json',allsets)
 write(R/'SYMMETRY_AUDIT1202.json',dict(status='PASS',puzzles=12,cross49=6,complete_keys=sum(x['complete_legal_keys']for x in rows),further_symmetries_found=0,rows=rows,keysets=pin(G/'outputs/reduced_keysets.json'),scope=__doc__,universal_reflection_proof='For e=1, u\'(27-a)+c\'=(-u)(27-a)+(c+28u)=u(a+1)+c mod83. tau\'[26-a]=tau[a], so every clock, site, chart and glyph is identical, including the49 boundary and BOS.',global_completeness_claim=False))
if __name__=='__main__':main()
