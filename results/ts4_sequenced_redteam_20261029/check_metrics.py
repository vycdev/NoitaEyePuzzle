import os,sys,json,hashlib,math
from pathlib import Path
sys.dont_write_bytecode=True
for v in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS']: os.environ[v]='1'
root=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2'); old=root/'results/marathon13_20261029'; here=Path(__file__).resolve().parent
sys.path.insert(0,str(old));sys.path.insert(0,str(root/'scripts'))
import shape,onset,independent as V,marathon8b_card_20261029 as C
C.OUT=here; C.GEN=here/'generated'
def rows(p):
 with p.open() as f:return [json.loads(x) for x in f if x.strip()]
def digest(p):
 b=Path(p).read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def compare(a,b,path=''):
 if isinstance(a,(int,float)) and not isinstance(a,bool) and isinstance(b,(int,float)) and not isinstance(b,bool):
  assert abs(a-b)<=1e-9,(path,a,b)
 elif isinstance(a,dict):
  assert isinstance(b,dict) and a.keys()==b.keys(),path
  for k in a:compare(a[k],b[k],path+'/'+str(k))
 elif isinstance(a,list):
  assert isinstance(b,list) and len(a)==len(b),path
  for i,(x,y) in enumerate(zip(a,b)):compare(x,y,path+'/'+str(i))
 else:assert a==b,(path,a,b)
p=json.loads((old/'protocol.json').read_text()); assert digest(old/'protocol.json')['sha256']==(old/'protocol.sha256').read_text().strip()
for pin in p['pins']:assert digest(pin['path'])==pin,pin['path']
add=json.loads((old/'PROVENANCE_ADDENDUM.json').read_text())
for x in add['prefreeze_pin_omissions']:assert digest(x['actual']['path'])==x['actual'] and x['actual']['sha256']==x['step121_hash']
for stage in ['pilot','confirm']:
 manifest=json.loads((old/'GENERATED_MANIFEST.json').read_text())['files']
 for name in [stage+'_packets.jsonl',stage+'_scores.jsonl']:
  x=next(y for y in manifest if Path(y['path']).name==name);assert digest(x['path'])==x
assert shape.fixtures()==json.loads((old/'D66_HAND_FIXTURE.json').read_text())
checks=[]
for stage,n in [('pilot',4),('confirm',8)]:
 packets=[x for x in rows(old/'generated'/f'{stage}_packets.jsonl') if x['id']=='TS4' and not x['control']][:n]
 scores={(x['trial'],x['id'],x['control']):x for x in rows(old/'generated'/f'{stage}_scores.jsonl')}
 for q in packets:
  s=scores[q['trial'],q['id'],False]; ca=C.score(q)[0]; rec=onset.recount(q['S']);lag,opp=V.independent_lags(q['S']);sh=shape.from_lags(lag,opp)
  for k,v in ca.items():compare(v,s[k],k)
  for k in ['S2','E8','P8','median_onset','pairs_with_returns','lag_counts','opportunities','bins']:compare(rec[k],s[k],k)
  compare(lag,rec['lag_counts']);compare(opp,rec['opportunities'])
  for k in ['shape','R_early','R_flat']:compare(sh[k],s[k],k)
  compare(q['values']['C6'],s['C6']);compare(sum(x['guards'] for x in q['trace']),s['guards']);compare(V.expected_deviance(rec['bins'],[sum(opp[a:b]) for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]]),s['shape'])
  checks.append([stage,q['trial']])
tb=root/'results/tc_late_onset_20261029'; sf=root/'results/tc_lag_profile_20261029'
for folder,names in [(tb,['confirm_packets.jsonl','confirm_scores.jsonl']),(sf,['saved_shape_scores.jsonl'])]:
 m=json.loads((folder/'GENERATED_MANIFEST.json').read_text())['files']
 for name in names:
  pin=next(x for x in m if Path(x['path']).name==name);assert digest(pin['path'])==pin
packets=[x for x in rows(tb/'generated/confirm_packets.jsonl') if x['id']=='TB3'][:8]; assert len(packets)==8
scores={(x['id'],x['trial']):x for x in rows(tb/'generated/confirm_scores.jsonl')};shapes={x['trial']:x for x in rows(sf/'generated/saved_shape_scores.jsonl') if x['id']=='TB3'}
for q in packets:
 s=scores[q['id'],q['trial']]; rec=onset.recount(q['S']);lag,opp=V.independent_lags(q['S']);compare(lag,rec['lag_counts']);compare(lag,s['lag_counts']);compare(opp,s['opportunities']);ca=C.score(q)[0]
 for k,v in ca.items():compare(v,s[k],k)
 compare(shape.from_lags(lag,opp)['shape'],shapes[q['trial']]['shape']);compare(V.expected_deviance(rec['bins'],[sum(opp[a:b]) for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]]),shapes[q['trial']]['shape'])
 compare([V.physical({**q['key'],'id':'BASE'},x)[0] for x in q['S']],q['pt'])
(here/'generated/metrics.json').write_text(json.dumps({'ts4':checks,'tb3':[q['trial'] for q in packets],'original_pins':len(p['pins']),'addendum':len(add['prefreeze_pin_omissions'])},indent=2)+'\n')
