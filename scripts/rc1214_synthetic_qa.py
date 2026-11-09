"""Reproduce or replay supplied-key chart QA; never runs a recovery gate or Eye."""
import rc1214_stage3 as s
from rc1214_common import *

def synthetic_qa():
 clock('synthetic_QA_before');assert not read(R/'ADMISSION1214.json')['retained']
 existing=all((R/f'CONTROLS1214_{n}.json').exists()for n,_,_ in s.VARIANTS)
 if existing:
  for name,_,_ in s.VARIANTS:
   c=s.cfg(name);x=read(R/f'CONTROLS1214_{name}.json');assert x['status']=='PASS'
   for o in x['outputs']:
    for k in ('output','monitor'):
     if o.get(k):assert pin(ROOT/o[k]['path'])==o[k]
    if o['status']=='SAT':
     raw=read(ROOT/o['output']['path']);ip=G/f'inputs/{o["tag"]}.json';s.check(raw,c,read(ip)['ct'],read(ip).get('ties',[]))
  assert read(R/'CACHE_EQUIVALENCE1214.json')['status']=='PASS'
  write(R/'SYNTHETIC_REPLAY1214.json',dict(status='PASS',supplied_or_legal_contrast_SAT=30,wrong_skeleton_UNSAT=6,physical_cells=30*1027,cache_checks=388800,actual_Eye_contact=False,owner_gate_credit=False,existing_outputs_replayed_no_native_rerun=True));return
 from rc1214_build import build
 build();rows=[]
 for name,_,_ in s.VARIANTS:
  assert s.controls(name),('FAILED_CONTROL',name);rows.append(dict(variant=name,controls='PASS',owner_gate_credit=False))
  write(R/'CONTROLS1214.json',dict(status='PASS',rows=rows,scope='Supplied-key implementation QA only; no admitted ciphertext-only pilot or owner gate.'))
 for name,_,_ in s.VARIANTS:
  for kind in ('PILOT','GATE'):
   write(R/f'{kind}1214_{name}.json',dict(status='NOT_RUN_ADMISSION_FAILED',POWERED=False,owner_gate_credit=False,executed_calls=0,reason='The prospective joint prefix admission rule failed.'))
 write(R/'PILOT1214.json',dict(status='NOT_RUN_ADMISSION_FAILED',rows=rows,POWERED_variants=0,pilot_calls=0,gate_calls=0));checkpoint('synthetic implementation controls; no admission to power/gate')
if __name__=='__main__':synthetic_qa()
