"""Declared after early K results. Descriptive action-free baselines; no verdict regrading."""
import collections,datetime as dt,hashlib,json,math,random,statistics
from pathlib import Path
O=Path(__file__).resolve().parent;G=O/'generated'
P=json.loads((O/'PROTOCOL.json').read_text());pilot=json.loads((O/'PILOT.json').read_text())
start=dt.datetime.now(dt.timezone.utc)
with (O/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':'posthoc_baseline_before','utc':start.isoformat(),'charged_seconds':(start-dt.datetime.fromisoformat(P['start_utc'])).total_seconds()})+'\n')

def seed(stage,i,stream):return int.from_bytes(hashlib.sha256(json.dumps([104000000,stage,i,stream],separators=(',',':')).encode()).digest()[:8],'big')

def auc(y,p):
 a=sum(y);b=len(y)-a
 if not a or not b:return None
 order=sorted(range(len(y)),key=p.__getitem__);s=0.;i=0
 while i<len(order):
  j=i+1
  while j<len(order) and p[order[j]]==p[order[i]]:j+=1
  s+=(i+j+1)/2*sum(y[k] for k in order[i:j]);i=j
 return (s-a*(a+1)/2)/(a*b)
plants=[json.loads(line) for line in (G/'plants.jsonl').read_text().splitlines()];rows=[]
for row in pilot['rows']:
 plant=plants[row['plant']];mode=row['mode'];r=random.Random(seed('split',plant['trial'],'shared'));pairdata=[];eq=[];lag=[];test=[]
 for i in range(9):
  for j in range(i+1,9):
   n=min(len(plant['pt'][i]),len(plant['pt'][j]));d=next(t for t in range(n) if plant['pt'][i][t]!=plant['pt'][j][t]);y=[int(plant['ct'][i][t]==plant['ct'][j][t]) for t in range(d+1,n)];tr=set(r.sample(range(len(y)),3*len(y)//4));test.extend(k not in tr for k in range(len(y)));eq.extend(int(plant['pt'][i][t]==plant['pt'][j][t]) for t in range(d+1,n));lag.extend(1/(t-d) for t in range(d+1,n));pairdata.append(y)
 scores={name:[] for name in ['lag_only','equality_only','equality_times_lag']}
 predictors={'lag_only':lag,'equality_only':eq,'equality_times_lag':[a*b for a,b in zip(eq,lag)]}
 for fit in range(20):
  nr=random.Random(seed('null',plant['trial'],f'{mode}:{fit}'));ys=[]
  for y in pairdata:
   q=y[:]
   if fit:nr.shuffle(q)
   ys.extend(q)
  for name,pred in predictors.items():scores[name].append(auc([v for v,t in zip(ys,test) if t],[v for v,t in zip(pred,test) if t]))
 for name,v in scores.items():
  if mode=='U' and name!='lag_only':continue
  rows.append({'plant':plant['i'],'mode':mode,'baseline':name,'real_AUC':v[0],'null_AUCs':v[1:],'null_median_AUC':statistics.median(v[1:]),'null_max_AUC':max(v[1:]),'success_by_primary_rank_rule':v[0]>max(v[1:]),'solver_real_AUC':row['real_heldout_AUC'],'solver_minus_baseline_AUC':row['real_heldout_AUC']-v[0]})
summary=[]
for mode in 'KEU':
 for name in ['lag_only','equality_only','equality_times_lag']:
  rs=[r for r in rows if r['mode']==mode and r['baseline']==name]
  if rs:summary.append({'mode':mode,'baseline':name,'n':len(rs),'successes':sum(r['success_by_primary_rank_rule'] for r in rs),'median_real_AUC':statistics.median(r['real_AUC'] for r in rs),'median_null_AUC':statistics.median(x for r in rs for x in r['null_AUCs']),'median_solver_minus_baseline_AUC':statistics.median(r['solver_minus_baseline_AUC'] for r in rs)})
out={'status':'POSTHOC_DESCRIPTIVE_ONLY','code_created_after_early_K_results':True,'started_after_primary_sealed':True,'frozen_reading_unchanged':pilot['reading'],'baselines':'No learned actions, S, read map or card labelling. Lag-only score1/(t-d); equality-only supplied K/E mask; product multiplies the two. Same frozen split and exact19pair-preserving shuffles. U receives only lag baseline; true equality oracle is not supplied to U. No parameters fit or chosen on heldout positions.','summary':summary,'rows':rows,'inference_limit':'The frozen shuffled-label rank rule can be passed by source/alignment information without action recovery. AUC advantage over these baselines is not a predeclared success criterion and cannot alter the reading.'}
(O/'POSTHOC_BASELINE.json').write_text(json.dumps(out,indent=2,allow_nan=False)+'\n');end=dt.datetime.now(dt.timezone.utc)
with (O/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':'posthoc_baseline_after','utc':end.isoformat(),'charged_seconds':(end-dt.datetime.fromisoformat(P['start_utc'])).total_seconds()})+'\n')
print(json.dumps(summary,indent=2))
