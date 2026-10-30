"""Rebuild scientific reports and compare regenerated packet traces and rows."""
import os
for n in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[n]='1'
import json,pathlib,collections,statistics,time
import numpy as np
from cohort import D,G,clock
import report,reducer

def trace(k,seq):
 D=k['deck'][:];q=[None]*k['d'];last=None;out=[]
 for a in seq:
  shift=0 if k['kind']=='K0' else sum(x+1 for x in q if x is not None);sites=[2*((i+shift)%41) if k['kind']=='RAIL' else k['read'][(i+shift)%len(k['read'])] for i in range(len(k['read']))];faces=[D[s] for s in sites];guard=k['guard'] and last is not None and last in faces
  if guard:faces[faces.index(last)]=D[k['spare']]
  c=faces[a];old=q.pop(0) if q else a;out.append((D[:],q[:],sites[a],a,c,old,guard));u=k['S'] if old is None else k['actions'][old];D=[D[i] for i in u]
  if k['d']:q.append(a)
  last=c
 return out
clock('rebuild_start');g=G/'main';rows=[json.loads(x) for x in (g/'scores.jsonl').read_text().splitlines()];packets=[json.loads(x) for x in (g/'packets.jsonl').read_text().splitlines()];regen=[json.loads(x) for x in (G/'main_empty_regeneration/packets.jsonl').read_text().splitlines()];by={(p['trial'],p['id']):p for p in packets};row={(r['trial'],r['id']):r for r in rows}
for p in regen:
 original=by[p['trial'],p['id']];assert p==original
 for a,b in zip(original['pt'],p['pt']):assert trace(original['key'],a)==trace(p['key'],b)
 assert reducer.score(p)==row[p['trial'],p['id']]
for t in {p['trial'] for p in packets}:
 group=[by[t,a] for a in report.ARMS];assert all(x['key']['deck']==group[0]['key']['deck'] for x in group)
empty=G/'empty_rebuild';empty.mkdir();s=report.summarize(rows);c=report.contrasts(rows);_,md=report.render_status('OK',rows)
for name,obj in [('MAIN_SUMMARY.json',s),('MAIN_CONTRASTS.json',c)]:
 (empty/name).write_text(json.dumps(obj,indent=2,sort_keys=True)+'\n');assert json.loads((empty/name).read_text())==json.loads((D/name).read_text())
(empty/'MAIN_TABLE.md').write_text(md);assert (empty/'MAIN_TABLE.md').read_bytes()==(D/'MAIN_TABLE.md').read_bytes()
ts=sorted({r['trial'] for r in rows});strata=collections.defaultdict(list)
for t in ts:
 r=row[t,'K0'];strata[r['language'],report.book(r)].append(t)
rng=np.random.default_rng(654900001);ix=np.concatenate([rng.choice(v,(10000,len(v))) for _,v in sorted(strata.items())],axis=1)
def rise(r):
 x=r['occupancy_1_4'];y=r['occupancy_5_8'];return None if x is None or y is None else y-x
intervals={}
for a,b in [(f'R_6_{d+1}',f'R_6_{d}') for d in range(1,5)]+[(f'R_6_{d}','R_6_3') for d in (1,2,4,5)]:
 dif={t:rise(row[t,a])-rise(row[t,b]) for t in ts};x=np.array(list(dif.values()));bs=np.array([[dif[int(t)] for t in rr] for rr in ix]).mean(axis=1);intervals[a+' minus '+b]={'mean':float(x.mean()),'interval95':[float(x) for x in np.quantile(bs,[.025,.975])]}
margin={};reversals={};fields=list(reducer.FLOORS)
for a in report.ARMS:
 margin[a]={f:[r['trial'] for r in rows if r['id']==a and abs(r[f]-threshold)<=1] for f,threshold in reducer.FLOORS.items()};margin[a]['S2_44_45_95_96']=[r['trial'] for r in rows if r['id']==a and r['S2'] in (44,45,95,96)]
for f in ('S2','occupancy_1_4','occupancy_5_8','occupancy_9_16','occupancy_17_32','occupancy_33_64'):
 reversals[f]={}
 for d in (2,3,4):
  ids=[]
  for t in ts:
   x,y,z=[row[t,f'R_6_{v}'][f] for v in (d-1,d,d+1)]
   if x is not None and y is not None and z is not None and (y-x)*(z-y)<0:ids.append(t)
  reversals[f][str(d)]=ids
extra={'definition':'Margin IDs are within one count of each floor or on either side of S2 band. Reversal IDs have opposite strict signs in consecutive within-block delay changes. Late-minus-early means occupancy_5_8 minus occupancy_1_4.','floor_margin_ids':margin,'local_reversal_ids':reversals,'late_minus_early_changes':intervals,'bootstrap_seed':654900001,'bootstrap_replicates':10000};(D/'MAIN_DETAILS.json').write_text(json.dumps(extra,indent=2,sort_keys=True)+'\n')
receipt={'status':'PASS','regenerated_packets':len(regen),'independently_recomputed_rows':len(regen),'state_traces_compared':len(regen)*9,'shared_base_decks':len(ts),'canonical_rebuilt_files':['MAIN_SUMMARY.json','MAIN_CONTRASTS.json','MAIN_TABLE.md'],'json_canonical_equal':True,'markdown_byte_equal':True};(D/'REBUILD.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt));clock('rebuild_checkpoint')
