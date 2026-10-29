import analyze as a, json, pathlib, subprocess, sys, random, numpy as np
D=a.D; g=D/'generated'; rows=[json.loads(x) for x in (g/'fixture32.jsonl').read_text().splitlines()]; result,_=a.process(rows,32,347000000,2000)
(g/'fixture32_rebuilt.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
assert (g/'fixture32_rebuilt.json').read_bytes()==(g/'fixture32_analysis.json').read_bytes()
# Rebuild every held-out integer spectrum directly, independently of floating point normalization.
m=a.validate(rows,32,347000000)
for f in range(8):
 for arm in a.CAND:
  h=[0]*120
  for i in range(32):
   if (i//2)%8!=f:
    for b in a.recount(m[i,arm,False]['S']):h[b-1]+=1
  assert h==result['spectra'][str(f)][arm]
for status in ('STOPPED','COMPLETED'):
 subprocess.run([sys.executable,str(D/'report.py'),str(g/'fixture32_analysis.json'),str(g/('report_'+status+'.md')),status],check=True)
# Serialize the paired group-score plant; use the very same AUC and stratified resampling law.
plant={'LF4':[2.0]*32,'LF3':[0.0]*32};(g/'score_plant.json').write_text(json.dumps(plant)); plant=json.loads((g/'score_plant.json').read_text())
scores={(i,arm,False):plant[arm][i] for i in range(32) for arm in ('LF4','LF3')}
intervals,_=a.bootstrap_scores(32,2000,lambda mult:(scores,scores,scores))
assert a.auc(plant['LF4'],plant['LF3'])==1 and intervals['S2_refit']==[1,1]
(D/'ROUTE_CONTROLS.json').write_text(json.dumps({'fixture32_exact_reconstruction':True,'all_folds_integer_spectra_independently_recounted':True,'report_branches':['STOPPED','COMPLETED'],'serialized_separated_group_scores':{'auc':1,'interval':[1,1]},'limitation':'score plant exercises actual AUC and bootstrap code, not a physical production packet'},indent=2)+'\n')
