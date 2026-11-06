"""Independent permutation proof of the local projection's soundness."""
from op1099_local import *
from op1099_controls import physical_encode,physical_decode,brute

def main():
 assert_fallback();clock('stage2b_controls_before');rows=[]
 for n in [7,8]:
  m=recipe('PORT10',n,3);rng=random.Random(1099250100+n);sigma=list(range(n));rng.shuffle(sigma)
  pt=[[0,1,2]+[rng.randrange(3)for _ in range(9+b)]for b in range(3)];ct=physical_encode(m,pt,sigma);full,keys=brute(m,ct)
  window=5;truncated=[r[:window]for r in ct];local_classes,local_keys=brute(m,truncated)
  allowed={tuple(z[0][:3])for z in local_classes};forbidden=[p for p in itertools.product(range(3),repeat=3)if p not in allowed];assert forbidden
  oracle=G/f'local_controls/oracle{n}.json';write(oracle,dict(before_solver=True,recipe=m,ciphertext=ct,naming=sigma,full_classes=[list(map(list,z))for z in sorted(full)],local_classes=[list(map(list,z))for z in sorted(local_classes)],local_keys=local_keys,EMPTY_cribs=[list(p)for p in forbidden],permutations=math.factorial(n),window=window))
  cases=[]
  for p in itertools.product(range(3),repeat=3):
   z=local(m,ct,p,[3]*3,f'local_control{n}_'+''.join(map(str,p)),cap=30,lookahead=2)
   assert z['status']!='UNRESOLVED';assert(z['status']=='LOCAL_SAT')==(p in allowed);cases.append(z)
  passes=[]
  for text in full:
   for d in range(4):
    p=list(text[0][:d]);z=local(m,ct,p,[3]*3,f'local_full_witness{n}_{d}',cap=30,lookahead=2);assert z['status']=='LOCAL_SAT';passes.append(z)
  out=G/f'local_controls/result{n}.json';write(out,dict(cases=cases,full_legal_crib_checks=passes))
  rows.append(dict(n=n,permutations=math.factorial(n),full_classes=len(full),local_classes=len(local_classes),cribs=27,EMPTY=sum(z['status']=='EMPTY'for z in cases),LOCAL_SAT=sum(z['status']=='LOCAL_SAT'for z in cases),all_full_legal_cribs_pass=True,oracle=pin(oracle),result=pin(out)))
 # A full legal witness explicitly restricts to local witness, including lookahead.
 write(R/'LOCAL_CONTROLS1099.json',dict(status='PASS',rows=rows,soundness='Delete every ciphertext/source/action constraint strictly after windowW=maxopening+8. Restrict any full legal naming and plaintext to that prefix: all retained element, parity, swap, reset-sharing and permutation constraints still hold. Therefore local EMPTY implies no full extension. The deterministic prefix-origin collision is a necessary injective naming condition. A cap passes to expansion and never prunes.',parity_first='Fixed search branches the retained chronological parity variables before residual naming/source variables; search order does not change feasibility.',negative_oracles_written_before_solver=True,full_packet_legal_is_not_claimed_from_LOCAL_SAT=True))
 clock('stage2b_controls_complete');checkpoint('stage2b reduced proof of sound local feasibility')
if __name__=='__main__':main()
