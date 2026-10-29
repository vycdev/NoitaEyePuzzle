import json,hashlib,csv,datetime,collections,statistics
from pathlib import Path
p=Path('results/joint_corner_fresh_redteam_20261029');g=p/'generated'
with (g/'main_analysis.json').open() as f:z=json.load(f)
rows=z['rows'];assert len(rows)==384
paired={}
for level in ('S0','S1'):
 for arm in ('DP2','GX'):
  v={x['trial']:x for x in rows if x['id']==arm+'-'+level and not x['control']};u={x['trial']:x for x in rows if x['id']=='TB3-'+level and not x['control']}
  assert set(u)==set(v) and len(u)==32
  paired[arm+'-'+level+'_vs_TB3']={'neither':sum(not u[t]['onset'] and not v[t]['onset'] for t in u),'reference_only':sum(u[t]['onset'] and not v[t]['onset'] for t in u),'arm_only':sum(not u[t]['onset'] and v[t]['onset'] for t in u),'both':sum(u[t]['onset'] and v[t]['onset'] for t in u)}
for arm in ('TB3','DP2','GX'):
 u={x['trial']:x for x in rows if x['id']==arm+'-S0' and not x['control']};v={x['trial']:x for x in rows if x['id']==arm+'-S1' and not x['control']}
 paired[arm+'-S1_vs_S0']={'neither':sum(not u[t]['onset'] and not v[t]['onset'] for t in u),'S0_only':sum(u[t]['onset'] and not v[t]['onset'] for t in u),'S1_only':sum(not u[t]['onset'] and v[t]['onset'] for t in u),'both':sum(u[t]['onset'] and v[t]['onset'] for t in u)}
for name,c in z['cells'].items():
 r=[x for x in rows if x['id']==name.removesuffix('-control') and x['control']==name.endswith('-control')]
 c['closure_unknown']=sum(x['closure_status']=='UNKNOWN' for x in r);c['copy_mean']=statistics.mean(x['copy_fraction'] for x in r);c['event_mean']=statistics.mean(x['events_count'] for x in r);c['optional_event_mean']=statistics.mean(x['optional_events'] for x in r)
summary={'status':'COMPLETE','cells':z['cells'],'paired':paired,'audit':json.load(open(g/'main_audit.json')),'independent_detector':json.load(open(g/'main_independent_detector.json'))}
(p/'CENSUS.json').write_text(json.dumps(summary,indent=2,allow_nan=False)+'\n')
fields=['trial','id','control','language','onset','S2','E8','b','C6','flatness','bc','T_b','T_bc','EW_b','copy_fraction','events_count','optional_events','passages','extras','max_offsets','closures','closure_status','noncommuting','triangle_agreements','doubles','F_early','F_late','log_rate_slope','R_early_over_R_flat']+[f'lag{k}' for k in range(1,65)]+[f'opportunity{k}' for k in range(1,65)]
with (p/'CASES.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fields);w.writeheader()
 for r in rows:
  d={k:r[k] for k in fields if k in r};d.update({f'lag{i+1}':v for i,v in enumerate(r['lag'])});d.update({f'opportunity{i+1}':v for i,v in enumerate(r['opportunities'])});w.writerow(d)
files=['main_base.jsonl','main_packets.jsonl','main_detect.jsonl','main_analysis.json','main_audit.json','main_independent_detector.json','main_generate.log','main_detect.log','main_audit.log','pilot_fixed_base.jsonl','pilot_packets.jsonl','pilot_detect.jsonl','pilot_analysis.json','pilot_audit.json','pilot_independent_detector.json','historical_base.jsonl','saved24.jsonl','saved24_detect.jsonl','saved24_analysis.json']
manifest=[]
for name in files:
 f=g/name; data=f.read_bytes();manifest.append({'path':'generated/'+name,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()})
(p/'GENERATED_MANIFEST.json').write_text(json.dumps({'files':manifest,'regeneration':'See report; shared input provider points to the pinned lane-1 books and synthetic source factory.'},indent=2)+'\n')
closed=['PRE_PILOT_FREEZE.json','MAIN_FREEZE.json','CENSUS.json','CASES.csv','GENERATED_MANIFEST.json']
seal={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'SEALED before historical 229 full table/rows','hashes':{name:hashlib.sha256((p/name).read_bytes()).hexdigest() for name in closed}}
(p/'SEAL.json').write_text(json.dumps(seal,indent=2)+'\n');print(json.dumps(seal,indent=2))
