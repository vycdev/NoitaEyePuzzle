from common745 import *
import subprocess
from itertools import combinations
clock('stage2_audit_before');t=time.monotonic();trials=balanced(745012000,64);save('source_jobs.json',[{'trial':x} for x in trials],G)
with (G/'source_worker.log').open('w') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'source745.cjs'),str(G/'source_jobs.json'),str(G/'source_audit_final.jsonl')],env=env(),check=True,stdout=f,stderr=f)
rows=list(stream(G/'source_audit_final.jsonl'));settings=load(P/'SETTINGS.json')['settings'];by=collections.defaultdict(list)
for r in rows:
 by[r['law']].append(r);assert [len(s) for s in r['pt']]==LENGTHS
 expected=[max(n for g,n in [(list(range(9)),2),([0,1,2],24),([3,4,5,6,7,8],5),([4,6,7,8],9),([6,7,8],20)] if i in g and j in g) for i,j in combinations(range(9),2)]
 actual=[next((k for k,(x,y) in enumerate(zip(r['pt'][i],r['pt'][j])) if x!=y),min(len(r['pt'][i]),len(r['pt'][j]))) for i,j in combinations(range(9),2)];assert actual==expected
 if r['law']!='BASELINE':
  a=next(s for s in settings if s['id']==r['law']);m=collections.defaultdict(list)
  for i in range(9):
   for k in range(OPEN[i]+1,LENGTHS[i]):m[r['provenance'][i][k]].append((i,r['pt'][i][k]))
  repeated=0
  for vs in m.values():
   assert len({x[1] for x in vs})==1
   if len(vs)>1:assert len(vs)<=a['degree'] and len({x[0] for x in vs})==len(vs);repeated+=len(vs)
  assert repeated<=a['budget'] and repeated==r['plan']['repeated_positions']
# Shared baseline attempt accounting is joined by trial, never defaulted for rewritten sources.
baseline={r['trial']:r for r in by['BASELINE']};baseattempt={t:baseline[t].get('structural_attempts',1) for t in trials};summary={}
for law,v in by.items():
 c={f:[sum(r['curves'][f][j] for r in v) for j in range(64)] for f in ('same','cross','opp','crossOpp')};bins=((0,4),(4,8),(8,16),(16,32),(32,64));rates=lambda f,o:[sum(c[f][x:y])/sum(c[o][x:y]) for x,y in bins]
 z=dict(n=len(v),outer_attempts=sum(r['attempts'] for r in v),inherited_baseline_attempts=sum(baseattempt[r['trial']] for r in v),same_bins=rates('same','opp'),cross_bins=rates('cross','crossOpp'),cross_total=sum(c['cross'])/sum(c['crossOpp']),counts=c,legal=True)
 if law!='BASELINE':
  assert all(r['baseline_attempts']==baseattempt[r['trial']] for r in v)
  z.update(repeated_positions=C.qs([r['plan']['repeated_positions'] for r in v]),actual_retained_fraction=C.qs([len(r['plan']['retained_sites'])/r['plan']['offered'] for r in v]),conditional_rank=C.qs([sum(n-1 for n in collections.Counter(tag for i,s in enumerate(r['provenance']) for tag in s[OPEN[i]+1:]).values() if n>1) for r in v]))
 summary[law]=z
for law,z in summary.items():z['cross_gain']=z['cross_total']-summary['BASELINE']['cross_total']
graphs={law:{r['trial']:r['equality_graph_hash'] for r in v} for law,v in by.items()};dupes=[]
for a,b in combinations(graphs,2):
 if graphs[a]==graphs[b]:dupes.append([a,b])
assert not dupes,dupes
legal=[x['id'] for x in settings if summary[x['id']]['n']/summary[x['id']]['outer_attempts']>=1/20000]
save('SOURCE_AUDIT.json',dict(status='PASS',laws=summary,legal_settings=legal,whole_law_duplicates=dupes,sources=len(rows),trials=trials,attempt_scope='64 accepted sources each; same baseline attempts shared, not multiplied',legality='all lengths, tree, firstforks, alphabet, donor budget and degree independently checked; misses do not kill',seconds=time.monotonic()-t))
clock('stage2_checkpoint');print(json.dumps({x:{'same':z['same_bins'],'cross_gain':z['cross_gain'],'repeated':z.get('repeated_positions',{}).get('median')} for x,z in summary.items()}))
