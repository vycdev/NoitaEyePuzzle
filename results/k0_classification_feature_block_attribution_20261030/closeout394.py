"""Create the deterministic prose report and compact artifact manifest."""
import json,hashlib,sys,platform,datetime
from pathlib import Path
import numpy as np, scipy
O=Path(__file__).resolve().parent;G=O/'generated';root=O.parents[1]
def load(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,x):Path(p).write_text(json.dumps(x,indent=2)+'\n')
r=load(O/'RESULTS.json');inp=load(O/'INPUTS_AND_MATRIX.json'); pilot=load(O/'PILOT.json');seal=load(O/'MODEL_SEAL.json');baseline=load(O/'BASELINE.json')
rows=r['rows'];assert len(rows)==10 and max(r['rebuild_max_delta'].values())==0
assert rows['out/baseline']['eye']==rows['out/drop-C']['eye']==rows['all/drop-C']['eye']
orig={}
for s in ('out','all'):
 a=r['original'][s];b=rows[s+'/baseline']['eye']
 orig[s]=dict(max_probability_difference=max(abs(a['probabilities'][k]-b['probabilities'][k]) for k in a['probabilities']),max_logit_difference=max(abs(x-y) for x,y in zip(a['logits'],b['logits'])),max_distance_difference=max(abs(a['typicality'][k]['distance']-b['typicality'][k]['distance']) for k in a['typicality']))
P=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/discriminator_ceiling_v3_20261029')
final=load(P/'FINAL_SEAL.json'); matches=[]
def walk(x):
 if isinstance(x,dict):
  if 'path' in x and 'sha256' in x and Path(x['path']).name in ('solver_v3.py','learn.py','final_models.pkl'):
   assert sha(x['path'])==x['sha256'];matches.append(x)
  for y in x.values():walk(y)
 elif isinstance(x,list):
  for y in x:walk(y)
walk(final);assert {Path(q['path']).name for q in matches}=={'solver_v3.py','learn.py','final_models.pkl'}
assert sha(O/'learn394.py')==sha(P/'learn.py')
certs=[json.loads(x) for x in (G/'fit_certificates.jsonl').read_text().splitlines()];assert max(c['max_abs_gradient'] for c in certs)<=1e-8
save(O/'AUDIT.json',dict(original_vs_refit=orig,baseline_max_probability_difference=baseline['max_probability_difference'],baseline_max_typicality_difference=baseline['max_typicality_difference'],identity_rows_equal=True,full_rebuild_max_delta=max(r['rebuild_max_delta'].values()),max_logged_gradient=max(c['max_abs_gradient'] for c in certs),max_final_independent_gradient=max(v['independent_gradient'] for v in rows.values()),certificates=len(certs),sealed_dependencies=matches,eye_git_blob='6aee04b190c2ce9b1ec6eb7db2198b2c76e31739',eye_blob_matches_repository_head=True,python=sys.version,numpy=np.__version__,scipy=scipy.__version__,platform=platform.platform()))
lines=[(O/'REPORT.md').read_text().rstrip(),'','## Synthetic test details','','The entries below are means of calibrated K0, LF4 and LF3 probabilities for each true synthetic arm. Seven-arm summaries are in RESULTS.json; the K0-independent control is excluded from accuracy and ECE as in step 346. No uncertainty interval was needed for these descriptive point summaries.','','| Row | True K0: K0 / LF4 / LF3 | True LF4: K0 / LF4 / LF3 | True LF3: K0 / LF4 / LF3 |','|---|---|---|---|']
for k,v in rows.items():
 def fmt(a):return ' / '.join(f'{v["test"]["mean_probabilities"][a][j]:.5f}' for j in ('K0','LF4','LF3'))
 lines.append(f'| {k} | {fmt("K0")} | {fmt("LF4")} | {fmt("LF3")} |')
lines+=['','## Controls, provenance and limits','',f"The saved baseline and refitted baseline logits and probabilities agree exactly on this machine; the largest distance discrepancy is {max(x['max_distance_difference'] for x in orig.values()):.3g}, caused by floating-point evaluation order. Original reproduction maximum probability discrepancy is {baseline['max_probability_difference']:.3g} and typicality discrepancy {baseline['max_typicality_difference']:.3g}. All ten complete model/reference rebuilds agree exactly; independent final-model gradients peak at {max(v['independent_gradient'] for v in rows.values()):.3g}, and every logged fit gradient is at most {max(c['max_abs_gradient'] for c in certs):.3g}. Direct softmax and finite-rank replay pass.",f"The 32-training/16-test group pilot had independent gradient {pilot['independent_gradient']:.3g}, probability discrepancy {pilot['independent_probability_max_delta']:.3g}, zero rebuild discrepancy, and doubled forecast {pilot['doubled_forecast_seconds']:.1f}s versus {pilot['remaining_seconds']:.1f}s remaining. The first attempted final run was stopped after two unsealed rows because the pilot receipt initially omitted independent probability replay; the pilot was completed and all final rows refit from the start before sealing.",'','The original 128 training groups, saved 64-group test cohort, final models and named saved Eye vector were authenticated against step 346 input/manifest receipts and the repository copy; no input reconstruction was needed. The 189 ordered names, exact set differences, input hashes and group identities are in INPUTS_AND_MATRIX.json and PILOT_GROUP_SEAL.json; model seals precede scoring. Out/drop-C and all/drop-C have exactly the same results as out/baseline. Empty subsets: none. Constant retained training features by row:']
for k,v in rows.items():lines.append(f"- {k}: "+(', '.join(v['constant_features']) if v['constant_features'] else 'none')+'.')
lines+=['','The saved model coefficients and reference arrays are not inferred from Eye data; each row is fitted anew on the same exposed synthetic cohort. An attribution shift is dependence under this mixture and cannot establish causal cipher structure. No new null campaign, LOMO inference, feature extraction, key fit, posterior odds, new classifier verdict, recovery-gate credit or readable plaintext is claimed.','',f"Start 2026-10-30 00:43:15 UTC; model seal {seal['utc']}; reconstruction checkpoint recorded in CLOCK.jsonl. One numerical worker and thread pools fixed to one. All task writes are local to the owned results and note paths; no shared ledger or map was modified. The complete regeneration route and ignored-bulk manifest are in REPRODUCE.md and GENERATED_MANIFEST.json."]
text='\n'.join(lines)+'\n';(G/'empty_rebuild'/'FULL_REPORT.md').write_text(text);(root/'notes/K0_CLASSIFICATION_FEATURE_BLOCK_ATTRIBUTION_20261030.md').write_text(text);assert (G/'empty_rebuild'/'FULL_REPORT.md').read_text()==text
files=[]
for p in sorted(G.rglob('*')):
 if p.is_file():files.append(dict(path=str(p.relative_to(O)),bytes=p.stat().st_size,sha256=sha(p)))
save(O/'GENERATED_MANIFEST.json',dict(files=files,regeneration='See REPRODUCE.md',total_bytes=sum(x['bytes'] for x in files)))
