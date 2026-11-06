"""Exact seeded-circuit comparisons, then immutable executable domain freeze."""
from dd1104_seeded import *
import py_compile

def main():
 clock('stage1_seeded_controls_before');rows=[]
 assert read(R/'DOMAIN_CONTROLS1104.json')['status']=='PASS'
 for row in read(R/'DOMAIN_CONTROLS1104.json')['reduced']:
  if 'artifact'not in row:continue
  x=read(ROOT/row['artifact']['path']);m=x['recipe'];ct=x['ciphertext'];base=Domain(m,ct).run();actual=set();calls=[]
  for pair in itertools.product(range(m['A']),repeat=2):
   o=solve_seeded(m,ct,pair,cap=10,limit=65536,base=base);assert o['status']=='COMPLETE'
   actual.update(canon(w['text'])for w in o['witnesses']);calls.append(dict(pair=pair,status=o['status'],classes=len(o['witnesses']),seconds=o['seconds']))
  expected={canon(w['text'])for w in x['witnesses']};assert actual==expected
  rows.append(dict(recipe=m['name'],n=m['n'],case=row['case'],classes=len(actual),all_9_pair_union_exact=True,calls=calls))
 write(R/'SEEDED_CIRCUIT_CONTROLS1104.json',dict(status='PASS',rows=rows,inverse_coordinate_change='N_g=sigma^-1(g);origin-component equality circuit is algebraically identical to1086/1099;blocks the same full source-vector classes.'))
 binary=G/'domain1104.pyc';py_compile.compile(str(ROOT/'scripts/dd1104_domain.py'),cfile=str(binary),doraise=True,invalidation_mode=py_compile.PycInvalidationMode.CHECKED_HASH)
 paths=['dd1104_domain.py','dd1104_models.py','dd1104_common.py','dd1104_seeded.py','dd1104_controls.py','dd1104_freeze.py']
 write(R/'DOMAIN1104.json',dict(status='FROZEN_AFTER_ALL_CONTROLS',recipes=['PORT10','TOPDECK','BANK2','H27','PORT7','BANK1'],implementation=[pin(ROOT/'scripts'/p)for p in paths],domain_binary=pin(binary),python_executable=dict(path=sys.executable,sha256=sha(sys.executable)),soundness=pin(R/'DOMAIN_SOUNDNESS1104.md'),controls=[pin(R/p)for p in ['DOMAIN_CONTROLS1104.json','MATCHING_CONTROLS1104.json','SEEDED_CIRCUIT_CONTROLS1104.json']],naming_completion='Exact bipartite perfect matching and every edge support via alternating SCCs;no naming branch.',fixedpoint='Iterate every origin transition, source/action relation, observed source-origin pair and shared bijective naming to no deletion.',OPEN='necessary relaxation only;not a full key witness or naming selection',stage2_sample=read(ROOT/'results/openpair_1099_20261106/OPENPAIR1099.json')['random_sample'],leaf_cap_seconds=5,class_cap=256,stage2_pass_rule='No plants die,and >=50%of frozen180sample calls complete OR one parent+four strictnull729trees at2workers <=4500seconds. Incomplete classes are not ranked.',fresh_exposed_recipes=['TOPDECK','BANK2'],nine_path_pruning='Exact first-two-prefix origin assignment conditioned on domains; then frozen128uniform9letter paths perpacket, using first9shape[2,2,2,5,9,5,9,9,9]. Every rejected sample is necessary-domain infeasible. Report sampling precision.',Eye_unopened=True))
 clock('stage1_complete');checkpoint('stage1 proved whole-message domain executable freeze')
if __name__=='__main__':main()
