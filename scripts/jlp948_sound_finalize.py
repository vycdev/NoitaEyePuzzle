"""Finalize mandatory pre-anchor controls using the production finalizer."""
from jlp948_engine import *
from jlp948_finalize import finalize_domains
clock('stage2_final_before');tic=time.monotonic();audit=read(D/'LPROP_SOUNDNESS.json');faults=[]
for i in range(6):
 dom=[list(range(83))for _ in range(83)];wit=list(range(83))
 if i<3:dom[i].remove(i)
 else:
  for c in range(i):dom[c]=[0]
 try:finalize_domains(dom,wit)
 except AssertionError as e:faults.append(dict(fault=i,caught=True,production_finalizer=True,reason=str(e)))
 else:raise AssertionError('FAILED_CONTROL: planted finalizer fault escaped')
rows=[]
for r in audit['historical']:
 p=read(ROOT/r['input']);t=read(ROOT/r['answer']);key=t['key']
 if r['case']=='R0':
  ref=read(ROOT/'results/arc_solver_ladder_20261102/R0PILOT.json')['rows'][0]['input_hash'];q=copy.deepcopy(p);q['id']='r0pilot_N83_0';assert digest(q)==ref;write(D/'R0_REPLAY.json',dict(input_sha256=digest(q),expected=ref,exact=True))
  p.update(K=3,tree=[],passages=[],full_size=False)
 p['crib']=[[-1]*len(b)for b in p['cipher']];p['class_digest']=digest(input_plan(p));fixed=dict(D_partial={str(j):v for j,v in enumerate(key['D'])},read_partial={str(j):v for j,v in enumerate(key['read'])},actions_partial={str(j):maps(key)[j*83:(j+1)*83]for j in range(27)})
 z=core(p,key['read'],fixed,10,'fullkey_'+r['case']);assert z['status']=='SAT'and z['plaintext']==t['source']['pt'];rows.append(dict(case=r['case'],status='SAT',characters=1027,exact=True,independent_physical_reencryption=True))
audit.update(planted_faults=faults,production_fullkey_controls=rows,production_finalizer=pin(ROOT/'scripts/jlp948_finalize.py'),finalized_before_stage3=True);write(D/'LPROP_SOUNDNESS.json',audit);charge('stage2_final_controls',time.monotonic()-tic);clock('stage2_complete',label='LPROP_SOUND');print(canon(dict(faults=faults,fullkey=rows)))
