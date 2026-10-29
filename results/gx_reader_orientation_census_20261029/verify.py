import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import json,math,statistics,itertools,collections,datetime
from pathlib import Path
import census,audit
O=Path(__file__).resolve().parent;G=O/'generated'; census.clock('independent validation start')
seal=json.loads((O/'SEALED.json').read_text())
assert all(census.pin(z['path'])==z for z in seal['files'])
qs=census.load();bykey={audit.key(q):q for q in qs};rows=json.loads((G/'packets.json').read_text());ours=audit.validate_rows(rows,bykey)
selected=set()
for level in ['S0','S1']:
 for lang in ['en','fi']:
  trials=sorted({q['trial'] for q in qs if q['source_level']==level and q['language']==lang})[:2]
  selected.update(audit.key(q) for q in qs if q['source_level']==level and q['language']==lang and q['trial'] in trials)
assert len(selected)==16
records=collections.defaultdict(dict)
with (G/'opportunities.jsonl').open() as f:
 for line in f:
  z=json.loads(line);k=audit.key(z)
  if k in selected:
   a=(z['i'],z['j'],z['t']);assert a not in records[k];records[k][a]=z
characters=0
for index,q in enumerate(qs):
 k=audit.key(q);r=audit.independent(q,records[k] if k in selected else None);characters+=r['characters']
 assert all(r[t]==ours[k][t] for t in ('observed','early','opportunities'))
 if k in selected:assert len(records[k])==r['opportunities']
 if (index+1)%32==0:print('verified',index+1,flush=True)
for level in ['S0','S1']:
 for lang in ['en','fi']:
  for trial in {q['trial'] for q in qs if q['source_level']==level and q['language']==lang}:
   p=[q for q in qs if q['source_level']==level and q['language']==lang and q['trial']==trial];assert len(p)==2 and p[0]['source_hash']==p[1]['source_hash'] and p[0]['base_key_hash']==p[1]['base_key_hash'] and p[0]['pt']==p[1]['pt']
# Independently aggregate scientific opportunity records into a fresh destination.
dest=G/'independent_rebuild';dest.mkdir(exist_ok=True); acc=collections.defaultdict(lambda:collections.defaultdict(float));strata=collections.defaultdict(lambda:collections.defaultdict(lambda:collections.defaultdict(float)))
with (G/'opportunities.jsonl').open() as f:
 for line in f:
  z=json.loads(line);k=audit.key(z);assert k in ours;v=acc[k];v['opportunities']+=1;v['observed']+=z['ret'];v['early']+=z['ret']*(z['lag']<=8);v['uniform']+=z['uniform'];v['bank']+=z['bank']
  for sk in [('reader','same' if z['same'] else 'different'),('copy',z['copy']),('lag',z['bin'])]:
   a=strata[k]['|'.join(sk)];a['n']+=1;a['observed']+=z['ret'];a['uniform']+=z['uniform'];a['bank']+=z['bank'];a['F_sum']+=z['F'];a['weighted_fixed_sum']+=z['weighted_fixed']
issues=[]
for k,x in ours.items():
 for f,v in acc[k].items():
  if not math.isclose(x[f],v,rel_tol=1e-12,abs_tol=1e-10):issues.append([k,f,x[f],v])
 for sk,sv in x['strata'].items():
  for f in ['n','observed','uniform','bank','F_sum','weighted_fixed_sum']:
   v=strata[k][sk][f]
   if not math.isclose(sv[f],v,rel_tol=1e-12,abs_tol=1e-10):issues.append([k,sk,f,sv[f],v])
# Independently reconstruct aggregate metrics and paired exact tests from opportunity totals.
rebuild={};t=[]
for lev in ['S0','S1']:
 for control in [False,True]:
  keys=[k for k,x in ours.items() if x['source_level']==lev and x['control']==control];label=lev+('_control' if control else '_study');v={}
  for f in ['opportunities','observed','early','uniform','bank','residual','bank_minus_uniform','observed_minus_bank']:
   vals=[acc[k][f] if f in acc[k] else (acc[k]['observed']-acc[k]['uniform'] if f=='residual' else acc[k]['bank']-acc[k]['uniform'] if f=='bank_minus_uniform' else acc[k]['observed']-acc[k]['bank']) for k in keys];v[f]={'mean':sum(vals)/len(vals),'median':statistics.median(vals)}
  rebuild[label]=v
  official=json.loads((O/'AGGREGATES.json').read_text())[label]
  for f,x in v.items():
   for stat,val in x.items():
    if not math.isclose(val,official[f][stat],abs_tol=1e-9):issues.append([label,f,stat,val,official[f][stat]])
 groups=collections.defaultdict(dict)
 for k,x in ours.items():
  if x['source_level']==lev:groups[(x['trial'],x['language'])][x['control']]=k
 ds=[(acc[v[True]]['observed']-acc[v[True]]['uniform'])-(acc[v[False]]['observed']-acc[v[False]]['uniform']) for v in groups.values()];nz=[x for x in ds if abs(x)>1e-12];p=sum(math.comb(len(nz),i) for i in range(sum(x>0 for x in nz),len(nz)+1))/2**len(nz);t.append((lev,sum(x>0 for x in nz),len(ds)-len(nz),p))
for x,y in zip(t,json.loads((O/'TESTS.json').read_text())):
 if (x[0],x[1],x[2],x[3])!=(y['level'],y['positive'],y['ties'],y['p']):issues.append(['test',x,y])
(dest/'totals.json').write_text(json.dumps(rebuild,indent=2)+'\n');(dest/'tests.json').write_text(json.dumps(t,indent=2)+'\n')
census.clock('physical and fresh aggregate audit complete, before historical comparison')
# Historical attribution only after the closed seal and independent rebuild.
histpath=Path('/Users/vycdev/code/NoitaEyePuzzle/results/s2_provenance_attribution_20261029/generated/attributions.jsonl')
with histpath.open() as f:historical=[z for line in f if (z:=json.loads(line))['mechanism']=='GX' and z['source_level'] in ('S0','S1')]
diff=audit.compare(rows,historical)
receipt=dict(sealed=True,physical_decode_reencrypt=128,characters=characters,opportunity_reader_delta_records=16,full_records_checked=sum(len(v) for v in records.values()),paired_source_base_key_checks=64,independent_aggregate_differences=issues,historical_pin=census.pin(histpath),historical_differences=diff,historical_fields='S2, first-eight counts, opportunity counts; schema projected before freeze; values opened only after seal',status='PASS' if not issues and not diff else 'FAIL')
census.save(O/'AUDIT.json',receipt);census.clock('historical comparator and audit checkpoint');assert receipt['status']=='PASS'
