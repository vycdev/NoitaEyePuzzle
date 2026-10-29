"""Post-result comparison only; independent null output is already recorded."""
import os
for v in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS']:os.environ[v]='1'
import ast,json,random,hashlib
import numpy as np
from scipy.stats import rankdata,norm,beta
from redteam_detector_20261029 import ROOT,OUT,save,checkpoint,detect
from redteam_null_20261029 import Detector,diagnostics,ess
checkpoint('stage4_post_result_audit_start')
# Only function definitions from the original diagnostics, avoiding its historical controller imports.
path=ROOT/'scripts/selection_matched_families_diagnostics_20261028.py'
tree=ast.parse(path.read_text());defs=[x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name in ['split','rank_normal','rhat','ess','diagnostic']]
ns=dict(np=np,norm=norm,rankdata=rankdata,math=__import__('math'));exec(compile(ast.Module(body=defs,type_ignores=[]),str(path),'exec'),ns)
x=json.load(open(OUT/'STAGE4_ENDPOINTS.json'));comp={}
for key,data in [('changed',x['changed']),('extra',x['extras'])]:
 a=np.asarray(data,dtype=float);old=ns['diagnostic'](a);new=diagnostics(a)
 errs={k:abs(old[k]-new[k]) for k in ['rank_split_rhat','folded_split_rhat','bulk_ESS','tail_ESS']};comp[key]=dict(max_abs_difference=max(errs.values()),differences=errs)
 assert max(errs.values())<1e-8
# Original graph saved by the certified sampler preparation, consulted only after production.
original=ROOT.parents[1]/'results/selection_matched_families_20261028/generated/NULL_STARTS.json'
z=json.load(open(original)) if original.exists() else None
print('original graph available',z is not None,flush=True)
# Audit 32 widely spaced full packets with the original-independent Python equality-pattern detector.
chosen={(i*257)%8192 for i in range(32)};rows=[]
with (OUT/'generated/NULL_PACKETS.jsonl').open() as f:
 for i,line in enumerate(f):
  if i not in chosen:continue
  p=json.loads(line);H=detect(p['S']);offsets={}
  from redteam_run_counter_20261029 import AE
  for h in H:offsets.setdefault((h['i'],h['j']),set()).add(h['offset'])
  expected=dict(count=len(H),extra=sum((h['i'],h['j'],h['start'],h['end'],h['other_start']) not in AE for h in H),max_offsets=max([len(a) for a in offsets.values()] or [0]))
  result=p['row'];rows.append(dict(index=i,match=all(expected[k]==result[k] for k in expected)))
  assert rows[-1]['match']
events=(np.asarray(x['extras'])>=13).astype(float);split=np.concatenate([events[:,:1024],events[:,1024:]],axis=0);neff=ess(split);p=float(events.mean())
lo=float(beta.ppf(.025,13,8192-13+1));hi=float(beta.ppf(.975,14,8192-13))
save('STAGE4_AUDIT.json',dict(original_diagnostics_comparison=comp,independent_python_vs_native_detector_packets=len(rows),mismatches=[r for r in rows if not r['match']],original_graph_edge_count=int(np.asarray(z['allowed']).sum()) if z is not None else None,extra_event_ESS=neff,extra_event_MCSE=(p*(1-p)/neff)**.5,extra_binomial_interval_descriptive=[lo,hi],qualification='Interval is descriptive binomial reference; chains are empirically diagnosed, not proven finite-time independent. Historical step59 sampler source exposure remains disclosed in protocol.'))
checkpoint('stage4_post_result_audit_done')
