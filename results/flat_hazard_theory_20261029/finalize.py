"""Compact receipts and manifests, without opening any external research inputs."""
from pathlib import Path
import csv,json,hashlib,datetime,math
O=Path(__file__).resolve().parent;R=O.parents[1];G=O/'generated'
SOURCES=['FORMULA_VALIDATION','COUNTEREXAMPLES','ANNEALED_VALIDATION','COUPLED_TABLE','TC_SUPPORT_VALIDATION']
def pin(p):
 b=p.read_bytes();return {'path':str(p.relative_to(O)) if p.is_relative_to(O) else str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
allcells=[];group=[]
for name in SOURCES:
 d=json.loads((O/(name+'.json')).read_text());cs=d['cells'];passed=0;bins=0
 for c in cs:
  v=c.get('validation',c);passed+=v['pass_every_bin'];bins+=len(v['failed_bins'])
  allcells.append({'source':name,'cell':c['cell'],'units':v['n'],'unit_kind':'coupled nine-body packet' if name=='COUPLED_TABLE' else 'physical pair','max_abs_z':max(map(abs,v['z'])),'failed_bins':v['failed_bins'],'strict_rule_verdict':'PASS' if v['pass_every_bin'] else 'WRONG_BY_REQUIRED_2SE_RULE','theorem_status':'Independent exact finite/physical checks retained; this label is the requested empirical acceptance rule, not a mathematical disproof.'})
 group.append({'source':name,'cells':len(cs),'all_bin_pass':passed,'failed_cells':len(cs)-passed,'failed_bins':bins})
a=json.loads((O/'ANALYTIC.json').read_text());tab=json.loads((O/'COUPLED_TABLE.json').read_text())
rows=[]
for c in tab['cells']:
 rows.append({'cell':c['cell'],'kind':c['kind'],'m':c['m'],'block_length':c['block_length'],'initial_k_min':min(c['initial_k_support']),'initial_k_max':max(c['initial_k_support']),'initial_k_median':c['initial_k_median'],'window32_p':c['window32']['p'],'window32_consistent':c['window32']['consistent_95'],'window64_p':c['window64_supplemental']['p'],'formula_every_bin_2SE':c['validation']['pass_every_bin'],'accepted_and_formula_2SE':c['window32']['consistent_95'] and c['validation']['pass_every_bin']})
with (O/'CONSTRAINT_TABLE.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
failed=[x for x in allcells if x['failed_bins']]
(O/'VALIDATION_REVIEW.json').write_text(json.dumps({'groups':group,'cells':len(allcells),'cells_passing_all_bins':sum(x['strict_rule_verdict']=='PASS' for x in allcells),'cells_failing_required_rule':len(failed),'bins':len(allcells)*5,'failed_bins':sum(len(x['failed_bins']) for x in allcells),'max_abs_z':max(x['max_abs_z'] for x in allcells),'independent_units':sum(x['units'] for x in allcells),'physical_pair_windows':sum(x['units']*(36 if x['unit_kind']=='coupled nine-body packet' else 1) for x in allcells),'no_reruns_or_seed_replacements_for_statistical_flags':True,'cell_verdicts':allcells,'all_flagged_applications_reported_wrong_under_user_rule':True,'limitations':'Cannot claim universal Monte Carlo validation. Exact recursions and pathwise witnesses are separately audited. No Eye arrays, language scoring, unknown-key fitting or recovery gate.'},indent=2)+'\n')
# Keys and a running checkpoint are regenerable new bulk, not historical artifacts.
for name in ['KEYS.json','COUNTEREXAMPLE_KEYS.json','COUPLED_TABLE_CHECKPOINT.json']:
 p=O/name
 if p.exists():p.replace(G/name)
manifest=[pin(p) for p in sorted(G.iterdir()) if p.is_file()]
(O/'GENERATED_MANIFEST.json').write_text(json.dumps({'files':manifest,'reproduce':'See REPRODUCE.md; all bulk outputs are task-local ignored generated files.'},indent=2)+'\n')
pins=[]
for p in sorted(O.glob('*.py')):pins.append(pin(p))
for name in ['scripts/related_text_models_20261025.cjs','scripts/mixing_dial_flatness_20261029.cjs','results/two_class_deck_20261029/worker.cjs','notes/DIFFERENTIAL_REJOIN_20261029.md','notes/MARATHON11_20261029.md','notes/TWO_CLASS_DECK_20261029.md','notes/RETURN_WINDOW_REDTEAM_20261029.md']:
 p=R/name;pins.append(pin(p))
lane2=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/two_class_deck_20261029/worker.cjs')
if lane2.is_file():
 remote=pin(lane2);pins.append(remote);assert remote['sha256']==pin(R/'results/two_class_deck_20261029/worker.cjs')['sha256']
(O/'PROVENANCE.json').write_text(json.dumps({'input_scope':'Published constants and explicitly named code/reports only; synthetic packets newly generated here. No raw Eye arrays or historical answer files. Ledger handoffs pinned separately.','pins':pins,'one_worker':True,'numerical_threads':1,'priority_limitation':'nice -n10 reported Operation not permitted; computation remained one process and one numerical thread. No setting change or other-process action.','geometry_correction':'Initial35-prefix transcription and handwritten active classes stopped on assertions; original logs and DESIGN retained, corrected36-prefix source partition independently asserted before successful table. No score-driven change or seed replacement.','postdesign_changes':'model.py changed only in published geometry/source partition before the successful coupled run; bulk movement/finalization is output housekeeping. Independent moment checks run against final model.'},indent=2)+'\n')
print(json.dumps({'groups':group,'cells':len(allcells),'failed_cells':len(failed),'failed_bins':sum(len(x['failed_bins']) for x in allcells),'max_abs_z':max(x['max_abs_z'] for x in allcells),'compatible_cells':[r['cell'] for r in rows if r['accepted_and_formula_2SE']],'new_bulk_files':len(manifest)}))
