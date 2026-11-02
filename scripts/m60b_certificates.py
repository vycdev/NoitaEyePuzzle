"""Compact two-key ciphertext-equivalence certificates after the global gate seal."""
from m60b_common import *
from m60b_recount import physical
from m60b_run import OLD,ORDER

def legal_key(m,key):
 # Independent literal domain from PROPOSALS, not production STATES.
 ns={'E1':27,'E2':729,'E3':27,'E4':13122,'E5':81,'N1':16,'N2':126,'N3':64,'N6':52,'N7':25}[m]
 return len(key)==4 and all(type(x) is int for x in key) and 0<=key[0]<ns and 0<=key[1]<(1 if m=='E4' else 27) and 1<=key[2]<=82 and 0<=key[3]<=82

def main():
 checkpoint('stage2_before_residual_certificates');start=time.monotonic();assert read(R/'ALL_GATE_OUTPUTS_SEAL.json')['before_any_gate_answer_reveal'];rows=[]
 for m in ORDER:
  fr=read(R/f'GATE_{m}_FREEZE.json')
  for p,h in fr['pins'].items():assert sha(ROOT/p)==h,('GATE_FROZEN_PIN_CHANGED',p)
  for i in range(4):
   true=read(G/'answers'/f'{m}_{i}.json');ct=read(G/'inputs'/f'{m}_{i}_PLANT.json')['ciphertext'];out=read(G/'outputs'/f'{m}_{i}_PLANT.json');c=out['candidates'][out['selected']]
   assert legal_key(m,true['key']) and legal_key(m,c['key']);assert physical(m,true['key'],true['plaintext'])==ct and physical(m,c['key'],c['plaintext'])==ct
   diff=[dict(body=b,position=t,planted=ABC[true['plaintext'][b][t]],recovered=ABC[c['plaintext'][b][t]]) for b in range(9) for t in range(L[b]) if true['plaintext'][b][t]!=c['plaintext'][b][t]]
   rows.append(dict(model=m,index=i,correct=1027-len(diff),residuals=diff,planted_key=true['key'],recovered_key=c['key'],planted_plaintext_sha256=digest(true['plaintext']),recovered_plaintext_sha256=digest(c['plaintext']),ciphertext_sha256=digest(ct),both_keys_legal=True,both_exact_reencrypted_values=1027,nontrivial_plaintext_equivalence_class=bool(diff),certificate='Every listed residual is part of this legal full-key alternative whose entire nine-body encryption equals the planted ciphertext.'))
 write(R/'GATE_EQUIVALENCE_CERTIFICATES.json',dict(rows=rows,all_36_legal_double_replays_pass=True,nonexact_cases=sum(bool(r['residuals']) for r in rows),proof_scope='Two explicit legal keys and different complete texts re-encrypt identically; this proves a nontrivial plaintext class for each nonexact case. Exact cases have no residual to certify.'))
 charge('stage2_residual_certificates',time.monotonic()-start);checkpoint('stage2_residual_certificates_complete',cases=len(rows),nonexact=sum(bool(r['residuals']) for r in rows))
if __name__=='__main__':main()
