#!/usr/bin/env python3
"""Synthetic-only two-parent runner validation, fixed seeds before generation."""
from a27_eye947_eye import *
from a27_eye947_recount import search_audit

def build():
 t=time.monotonic();checkpoint('stage2_build_before')
 for name in ['null759','detect759']:assert sha(ROOT/f'scripts/a27_eye947_{name}.cpp')==sha(ROOT/f'scripts/a30_speed942_{name}.cpp'),'NULL_KERNEL_COPY'
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/a27_eye947_null759.cpp'),str(ROOT/'scripts/a27_eye947_detect759.cpp'),'-o',str(G/'null759.dylib')],check=True)
 save(R/'NULL_BUILD.json',dict(source_hashes={n:sha(ROOT/'scripts'/n)for n in ['a27_eye947_null759.cpp','a27_eye947_detect759.cpp']},binary_sha256=sha(G/'null759.dylib')));charge('stage2_build',time.monotonic()-t);checkpoint('stage2_build_after')

def validate(rule):
 from a27_speed946_filler import natural
 from a27_speed946_common import sample
 from a27_speed946_runtime import ensure
 from a27_eye947_recount import gate_audit
 checkpoint('stage2_'+rule+'_before');t=time.monotonic();own.operation_start=t;assert read(R/'COUNT_CONTROLS.json')['label']=='PASS';assert gate_audit(rule)['gate_pass'];ensure(read(ROOT/f'results/a27_speed_20261102/GATE_CONFIG_{rule}.json'))
 rows=[]
 for j,bid in enumerate([434,903]):
  seed=947100000+10000*ORDER.index(rule)+100*j;key=sample(27,seed+1);pt=natural(27,bid,seed)['plaintext'];parent=physical(pt,key,rule);base=G/f'standin_{rule}_{j}';save(base/'TRUTH.json',dict(seed=seed,book=bid,key=key,plaintext=pt));save(base/'PARENT.json',dict(ciphertext=parent));result=execute(rule,parent,base)
  scans={}
  for name in ['NULL0','NULL1','NULL2','NULL3','PARENT']:
   p=base/f'{name}_SEARCH'
   if(p/'OUTPUT.json').exists():scans[name]=search_audit(p,rule)
  correct=0;all_exact=False
  if(base/'PARENT_SEARCH/OUTPUT.json').exists():
   out=read(base/'PARENT_SEARCH/OUTPUT.json');correct=sum(x==y for x,y in zip(sum(out['hits'][0]['plaintext'],[]),sum(pt,[])))if out['hits']else 0;all_exact=bool(out['hits'])and all(h['plaintext']==pt for h in out['hits'])
  passed=result['label']=='EYE_CANDIDATE'and correct==1027 and result['null_counts']==[0]*4 and len(scans)==5 and all(s['complete']for s in scans.values())
  rows.append(dict(index=j,seed=seed,book=bid,pass_validation=passed,result=result,correct=correct,all_accepted_texts_exact=all_exact,searches=scans,null_certificate_sha256=sha(base/'NULL_CERTIFICATES.json')if(base/'NULL_CERTIFICATES.json').exists()else None))
 save(R/f'RUNNER_VALIDATION_{rule}.json',dict(rule=rule,label='RUNNER_VALIDATED'if len(rows)==2 and all(r['pass_validation']for r in rows)else'RUNNER_BLOCKED',rows=rows,runner_sha256=sha(ROOT/'scripts/a27_eye947_eye.py'),null_builder_sha256=sha(ROOT/'scripts/a27_eye947_eyenulls.py')));charge('stage2_validate_'+rule,time.monotonic()-t);checkpoint('stage2_'+rule+'_after')
if __name__=='__main__':
 import sys
 if sys.argv[1]=='build':build()
 else:validate(sys.argv[1])
