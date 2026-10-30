#!/usr/bin/env python3
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import json,shutil
from pathlib import Path
import numpy as np
from recount import OUT,GEN,BASE,save,digest
source=BASE/'marathon26_return_timing_20261030'; tables=json.loads((GEN/'tables.json').read_text());cases=json.loads((GEN/'cases.json').read_text());th=json.loads((OUT/'THEORY_AUDIT.json').read_text()); comp=json.loads((OUT/'COMPARISON.json').read_text()); old=json.loads((source/'THEORY.json').read_text())
for a,b in zip(th['examples'],old['counterexamples']):
 assert a['N']==b['N'] and a['dp_risk']==b['exact']['risk'] and a['dp_first']==b['exact']['first_returns']
 assert sum(a['full_word_risk'][:4])==b['exact']['window_risk'][0] and sum(a['full_word_first'][4:])==b['exact']['window_returns'][1]
eye=json.loads((source/'EYE_OPPORTUNITIES.json').read_text()); w=np.array(eye['recurrent_opportunities']);cs=cases['426_K0'];rng=np.random.default_rng(437019999); groups=[[i for i,c in enumerate(cs) if c['language']==lang] for lang in ('en','fi')];ix=np.concatenate([rng.choice(g,(2000,len(g))) for g in groups],axis=1);arr=np.array([c['counts'] for c in cs]); reps=arr[ix].sum(axis=1);rates=np.divide(reps[:,2,:],reps[:,3,:],out=np.full((2000,64),np.nan),where=reps[:,3,:]!=0)*w; out=rates[:,:8].sum(axis=1)/rates[:,:32].sum(axis=1);ci=np.quantile(out,[.025,.975]).tolist()
dest=GEN/'final_reconstruction';
if dest.exists():shutil.rmtree(dest)
dest.mkdir();save(dest/'tables.json',tables);save(dest/'theory.json',th);save(dest/'comparison.json',comp);save(dest/'reweight.json',{'value':comp['k0_reweighted_e8'],'bootstrap95':ci,'seed':437019999})
lines=['# Numerical reconstruction','',f"{comp['record_count']} groups; {len(tables)} cells; {comp['scalar_and_integer_checks']} compared values; {len(comp['discrepancies'])} differences.",'','|Cell|first early|first late|','|---|---:|---:|']
for cell,c in tables.items():
 a,b=c['first_h']['windows'][:2];lines.append(f"|{cell}|{a['numerator']}/{a['denominator']}|{b['numerator']}/{b['denominator']}|")
lines+=['','|N|early first hazard|late first hazard|exact difference|','|---:|---:|---:|---:|']
for v in th['examples']:lines.append(f"|{v['N']}|{v['early']}|{v['late']}|{v['difference']}|")
lines+=['',f"K0 E8 {comp['k0_reweighted_e8']}; bootstrap95 {ci}; shared Eye opportunity receipt."]
(dest/'report.md').write_text('\n'.join(lines)+'\n')
assert digest(dest/'tables.json')==digest(GEN/'tables.json')
save(OUT/'RECONSTRUCTION.json',{'status':'PASS','empty_destination':str(dest.relative_to(OUT)),'numerical_report':digest(dest/'report.md'),'theory_saved_array_comparisons':'3/3 exact','bootstrap95':ci})
print('rebuilt; CI',ci)
