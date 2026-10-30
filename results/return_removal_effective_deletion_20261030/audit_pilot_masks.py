#!/usr/bin/env python3
"""Audit and separately seal existing pilot masks; does not score any packet."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[k]='1'
import importlib.util,json,pathlib,datetime,time
P=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('frozen376',P/'run.py'); x=importlib.util.module_from_spec(spec); spec.loader.exec_module(x)
t=time.monotonic(); x.clock('before retrospective mask audit'); x.auth(); rows=x.load(); records=json.loads((P/'generated/pilot.json').read_text()); out=[]
for g in range(2):
 group=[]; assert len(records[g])==64
 for i,(r,row) in enumerate(zip(records[g],rows[g][:64])):
  assert r['trial']==row['trial']; R,U,E=x.independent_sets(row['S'])
  assert r['R']==[sorted(z) for z in R] and r['U']==[sorted(z) for z in U] and r['E']==[sorted(z) for z in E]
  assert r['mask_seed']==376010000+1000*g+i and r['masks']==x.masks(U,E,r['mask_seed'])
  group.append({k:r[k] for k in ('trial','packet_sha','opening','R','U','E','mask_seed','intervention_seed','masks')})
 out.append(group)
p=P/'generated'/'retrospective_pilot_masks.json'; x.dump(p,out)
x.dump(P/'PILOT_MASK_AUDIT.json',{'status':'PASS','packets':128,'masks_per_packet':200,'sha256':x.sha(p),'bytes':p.stat().st_size,'scoring':False,'recorded_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'seconds':time.monotonic()-t,'limitation':'retrospective audit only: masks were not sealed before pilot scores'})
x.clock('after retrospective mask audit')
