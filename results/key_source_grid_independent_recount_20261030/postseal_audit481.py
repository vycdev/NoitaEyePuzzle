#!/usr/bin/env python3
"""Supplementary post-seal producer-table audit and independent power interval.
Authored after producer table structures were inspected; not part of frozen decisions.
"""
import collections,hashlib,json,pathlib,statistics
import numpy as np
P=pathlib.Path(__file__).resolve().parent; B=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/key_source_two_lever_corner_20261030'); G=P/'generated'
f=G/'measurements.json'; seal=json.loads((P/'SEAL_481.json').read_text()); assert hashlib.sha256(f.read_bytes()).hexdigest()==seal['sha256']
x=json.loads(f.read_text()); agg=x['aggregate']; errors=[]; checks=0
def equal(label,a,b):
 global checks
 checks+=1
 if a!=b: errors.append({'field':label,'independent':a,'producer':b})
def scalar(label,a,b):
 global checks
 checks+=1
 if a is None or b is None:
  if a!=b: errors.append({'field':label,'independent':a,'producer':b})
 elif abs(a-b)>1e-12: errors.append({'field':label,'independent':a,'producer':b})
for stage,filename in [('coarse','COARSE.json'),('pilot','PILOT_FINALIZED.json')]:
 producer=json.loads((B/filename).read_text())['cells']
 our={k.split('/',1)[1]:v for k,v in agg.items() if k.startswith(stage+'/')}
 equal(stage+'.cell_ids',set(our),set(producer))
 for name,a in our.items():
  b=producer[name]; prefix=stage+'/'+name
  for key in ('n','joint','corner'): equal(prefix+'.'+key,a[key],b[key])
  equal(prefix+'.floors',a['floor_hits'],b['floors'])
  for key in ('S2','E8'): scalar(prefix+'.'+key,a[key],b[key]['median'])
  for z,w in zip(a['joint_interval'],b['joint95_CP']): scalar(prefix+'.joint_CI',z,w)
  h=b['first_return']; scalar(prefix+'.H',a['H'],h['H'])
  for key,start,end in [('1_4',0,4),('5_8',4,8)]:
   equal(prefix+'.events_'+key,a['events_'+key],sum(h['events'][start:end]))
   equal(prefix+'.risk_'+key,a['risk_'+key],sum(h['risk'][start:end]))
cal=json.loads((B/'CALIBRATION_S2_ONLY.json').read_text())['curves']
for z in x['calibration']:
 row=cal[z['key']+'_'+z['path']][z['step']]
 for k,l in [('dose','dose'),('median','S2')]: scalar('cal '+str((z['candidate'],z['step'],k)),z[k],row[l])
 equal('cal halves '+str((z['candidate'],z['step'])),[z['first'],z['last']],row['half_medians'])
control=json.loads((B/'PILOT_CONTROL.json').read_text()); verdict=json.loads((B/'VERDICT.json').read_text()); selection=json.loads((B/'SELECTION.json').read_text())
equal('control verdict',x['authoritative_stop'],control['verdict']);equal('final verdict',x['authoritative_stop'],verdict['verdict'])
equal('retained',[(z['key'],z['path'],z['dose']) for z in x['retained']],[(z['key'],z['path'],z['dose']) for z in control['retained']])
for field in ('selected','eligible'):
 ours=x['retained' if field=='selected' else 'eligible']
 equal('selection.'+field,[(z['key'],z['path'],z['dose'],z['median'],z['first'],z['last']) for z in ours],[(z['key'],z['path'],z['dose'],z['S2'],*z['half_medians']) for z in selection[field]])
equal('temporary pilot label',json.loads((B/'PILOT.json').read_text())['verdict'],'PILOT_PASS')
summary=json.loads((B/'SELECTED_CELL_SUMMARY.json').read_text())
for z in x['retained']:
 name=f"{z['key']}_{z['path']}_{z['dose']}"; a=agg['pilot/'+name]; b=summary[name]
 for ka,kb in [('S2','pilot_S2'),('E8','pilot_E8')]: scalar('selected.'+name+'.'+ka,a[ka],b[kb]['median'])
 equal('selected.'+name+'.joint',a['joint'],b['pilot_joint'])
coarse=agg
suf={k:coarse[f'coarse/{k}_SUF_1']['S2']-coarse[f'coarse/{k}_SUF_0']['S2'] for k in ('K0','OR4','OR2','OR0')}
lever={p:coarse[f'coarse/OR0_{p}']['S2']-coarse[f'coarse/K0_{p}']['S2'] for p in ('SUF_0','SUF_0.25','SUF_0.5','SUF_1','FULL_1')}
rows=x['rows']; originals={(r['stage'],r['trial'],r['id']):r for r in rows if not r['null']}
doubles=sum(sum(a==b for s in r['S'] for a,b in zip(s,s[1:])) for r in rows)
histogram_mismatches=sum(any(collections.Counter(a)!=collections.Counter(b) for a,b in zip(r['S'],originals[(r['stage'],r['trial'],r['id'][:-5])]['S'])) for r in rows if r['null'])
equal('doubles',doubles,0); equal('null_histogram_mismatches',histogram_mismatches,0)
nat={r['trial']:r for r in rows if r['stage']=='coarse' and r['id']=='K0_SUF_0'}; plant={r['trial']:r for r in rows if r['stage']=='coarse' and r['id']=='PLANT_FULL'}; assert nat.keys()==plant.keys()
diff=[(plant[t]['E8']-v['E8'],v['language']) for t,v in nat.items()]; rng=np.random.default_rng(481000002); strata=[[v for v,lang in diff if lang==l] for l in ('en','fi')];boot=[]
for _ in range(4000):
 sample=[g[int(j)] for g in strata for j in rng.integers(0,len(g),len(g))]; boot.append(float(np.mean(sample)))
ci=[float(t) for t in np.quantile(boot,[.025,.975])]; median=statistics.median(v for v,l in diff)
out={'method':'post-seal supplementary audit; independent bootstrap seed 481000002','checks':checks,'discrepancies':errors,'doubles':doubles,'null_histogram_mismatches':histogram_mismatches,'coarse_suf_endpoint_changes':suf,'coarse_OR0_minus_K0':lever,'power':{'paired_median_E8_shift':median,'paired_mean_E8_shift':statistics.mean(v for v,l in diff),'independent_mean_bootstrap95':ci,'passes':median<=-.10 and ci[1]<0},'producer_verdict':verdict,'selection_receipt_type':type(selection).__name__}
(G/'postseal_audit.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out,indent=2));assert not errors
