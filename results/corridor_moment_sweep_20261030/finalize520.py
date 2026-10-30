"""Materialize second-pass outputs in fresh storage and create delivery receipts."""
from continue520 import *
from pathlib import Path
import shutil
from offset520 import verify as verify_offset
clock('delivery_verification_start')
assert json.loads((D/'STATUS.json').read_text())['status']=='COMPLETE'
rebuild=json.loads((GEN/'rebuild.json').read_text());first=json.loads((GEN/'table.json').read_text());laws_=laws();certs=json.loads((GEN/'certificates.json').read_text())
table_validate(rebuild,MENU,laws_,first)
empty=GEN/'empty_rebuild'
if empty.exists():shutil.rmtree(empty)
empty.mkdir(); save(empty/'menu.json',[list(x) for x in MENU]);save(empty/'source_projection.json',laws_);save(empty/'moments.json',rebuild);save(empty/'certificates.json',certs)
csv_text,summary=render(rebuild,certs);(empty/'table.csv').write_text(csv_text);save(empty/'decisions.json',summary)
assert csv_text.splitlines()==(D/'TABLE.csv').read_text().splitlines() and summary==json.loads((D/'SUMMARY.json').read_text())
# Margin-based frontier with conservative tolerance: retain ties and near ties.
sm=summarize(rebuild,certs);tol=(2e-8,2e-8,2e-6)
offset=verify_offset();save(D/'OFFSET_EQUIVALENCE.json',offset)
representatives=[r for r in sm if r['id'][2]==0]
pair_frontier=[]
for i,r in enumerate(representatives):
 x=r['balanced']['margins']
 if not any(i!=j and all(y>=v for y,v in zip(z['balanced']['margins'],x)) and any(y>v for y,v in zip(z['balanced']['margins'],x)) for j,z in enumerate(representatives)):
  pair_frontier.extend([r['id'][:2]+[0],r['id'][:2]+[1]])
ambiguous_dominance=[]
near_identical=[]
for r in representatives:
 for z in representatives:
  if r is z:continue
  delta=[a-b for a,b in zip(z['balanced']['margins'],r['balanced']['margins'])]
  if all(abs(delta[k])<=tol[k] for k in range(3)):near_identical.append([r['id'],z['id']])
  if all(delta[k]>=-tol[k] for k in range(3)) and any(delta[k]>tol[k] for k in range(3)) and not all(delta[k]>tol[k] for k in range(3)):
   ambiguous_dominance.append([r['id'],z['id']])
assert not ambiguous_dominance and not near_identical
possible=[]
for i,r in enumerate(sm):
 x=r['balanced']['margins']; dominated=False
 for j,z in enumerate(sm):
  if i==j:continue
  y=z['balanced']['margins']
  if all(y[k]-x[k]>tol[k] for k in range(3)):
   dominated=True;break
 if not dominated:possible.append(r['id'])
source_q=max(sum((n/b['total'])**2 for n in b['counts']) for b in laws_)
assert source_q<.25
passes=[r for r in sm if r['decision']=='PASS'];cert_lookup={tuple(c['id']):c for c in certs}
assert len(passes)==10 and not summary['unknown']
for r in passes:assert cert_lookup[tuple(r['id'])]['decision']
maxratio=max(sm,key=lambda r:r['balanced']['ratio']); bestpass=max(passes,key=lambda r:r['balanced']['ratio'])
mins=[min(abs(r['balanced']['margins'][j]) for r in sm if not r['exact_certified']) for j in range(3)]
pair_equal=[]
for a,b in [(x,y) for x in certs for y in certs if x['id'][0:2]==y['id'][0:2] and x['id'][2]==0 and y['id'][2]==1]:
 pair_equal.append(dict(pair=a['id'][:2],all_exact_equal=all(F(a[k])==F(b[k]) for k in ('early','late','S2'))))
receipt=dict(rows=312,passed=[r['id'] for r in passes],pass_details=passes,unknown=summary['unknown'],failed=summary['failed'],frontier_float_with_proven_offset_ties=pair_frontier,possible_frontier_conservative=possible,ambiguous_dominance=ambiguous_dominance,near_identical_representatives=near_identical,epsilon_pairwise=tol,offset_equivalence=offset,max_source_q=source_q,min_uncertified_absolute_margins=mins,max_ratio_cell=maxratio,best_pass_ratio=bestpass,certified_pair_equal=pair_equal,source_law_projection_sha256=sha(canonical(laws_)),rebuilt_table_sha256=sha((empty/'moments.json').read_bytes()))
save(D/'FINAL_ANALYSIS.json',receipt)
save(empty/'report_data.json',receipt)
manifest=[]
for p in sorted(GEN.rglob('*')):
 if p.is_file():manifest.append(dict(path=str(p.relative_to(D)),bytes=p.stat().st_size,sha256=sha(p.read_bytes())))
save(D/'GENERATED_MANIFEST.json',dict(files=manifest,command='/Users/vycdev/eyeloop/venv/bin/python results/corridor_moment_sweep_20261030/continue520.py; /Users/vycdev/eyeloop/venv/bin/python results/corridor_moment_sweep_20261030/finalize520.py'))
clock('delivery_verification_checkpoint')
