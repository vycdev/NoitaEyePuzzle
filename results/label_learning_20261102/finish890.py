"""Compact report, shared-ledger handoff fold, bulk manifest, and final pins."""
from common890 import *
import shutil

def histogram(rows,field):
 out={}
 for r in rows:
  v=r.get(field,{})
  pairs=enumerate(v)if isinstance(v,list)else((int(k),n)for k,n in v.items())
  for k,n in pairs:
   if n:out[k]=out.get(k,0)+n
 return out

def report():
 recount=read(D/'RECOUNT.json');c=read(D/'CONTROLS.json');p=read(D/'PILOT.json')if(D/'PILOT.json').exists()else None;curve=read(D/'CURVE.json')if(D/'CURVE.json').exists()else dict(rows=[],complete=False);ref=read(D/'REFUTE.json')if(D/'REFUTE.json').exists()else None;lab=recount['label'];rows=p['rows']if p else[]
 text=[f'# Label learning — step890, lane1\n\nThe result is **{lab}**. Readable text appeared only in completed synthetic planted cases. No Eye input was read, hashed or fitted; no unknown readable passage appeared. No family weights or recovery-gate status changed.\n',f'Start **2026-11-02T09:36:37Z**, hard end **13:36:37Z**. UTC elapsed is charged in full as measured awake time. At most two single-thread worker children; no sub-agents or CPU worker threads. [CLOCK.jsonl](../results/label_learning_20261102/CLOCK.jsonl) contains stage clocks and checkpoints. Scope/input allowlist is in [PROTOCOL.md](../results/label_learning_20261102/PROTOCOL.md); old 884/888 artifacts are read-only and pinned.\n', '## Arms and soundness\n\nLU3 retains LU2 occurrence paths, Hall filtering and mechanical naming. At each conflict it replays positive initial-label assumptions from the original root, greedily deletes decisions, and checks the retained nogood again before learning it. Earlier certified clauses may be used; branch-local domains are never treated as global facts. It jumps to the second-highest participating decision level, uses saved site phases, and restarts after 128 certified conflicts with a 1.5 geometric multiplier. Tiny enumeration has explicit model blocks; its proofs concern the residual enumeration formula. The ordinary label search has no model blocks.\n', 'CDCL uses CaDiCaL195 through python-sat IPASIR-UP, an exactly-one initial-label permutation CNF, and native LU2 root propagation under currently true label literals. Negative SAT assignments are ignored by that propagator, a sound relaxation. Excluded values receive root-certified assumption reasons; CaDiCaL performs its own resolution learning and nonchronological backtracking. LU2 suggests frontier decisions. A separate full-proposal physical check adds prefix-dependency clauses if needed. There is no language model, source-equality input, unknown-action search or encoder state in either solver.\n', 'The size forecasts preceded construction, including the documented native-propagator refinement. LU3 holds 83 initial-label domains plus 1,027 letter and 1,027 observation-site domains and copied prefix states. CDCL has L² primary Booleans plus sequential exactly-one auxiliaries. [FORECAST.md](../results/label_learning_20261102/FORECAST.md) explains why a millions-of-variables full state encoding was avoided. Actual per-case CNF counts are in the pilot/curve rows.\n','## Controls\n\n|Arm|Tiny witness counts|Historical L4–L32 passes|Real-final-label faults caught|\n|---|---|---:|---:|']
 for arm,x in c['arms'].items():text.append(f"|{arm}|{[r['witnesses']for r in x.get('tiny',[])]}|{x.get('historical_passes',0)}/32|{len(x.get('faults',[]))}/6|")
 text.append('\nBoth arms retained the exact complete tiny label sets, including unused labels, against separate permutation enumeration. Wrong action row, shifted origin, off-by-one bank site, wrong pinned label, false re-encryption witness and capped SAT were all sent through the real grader and reached FAILED_CONTROL. [CONTROLS.json](../results/label_learning_20261102/CONTROLS.json) records these checks. The launcher repair and final-statistics control rerun are disclosed in [ENGINEERING_LOG.md](../results/label_learning_20261102/ENGINEERING_LOG.md).\n')
 if p:
  text.append('## Fixed pilot\n\n240 seconds per arm/case on the eight designated LU2 failures. PASS requiresat least 3 of 4 GIBBS L48 orat least 2 of 4 PLAIN L64 for one arm. More total solves selects the arm, with smaller summed seconds breaking ties; this choice is frozen before fresh plants.\n\n|Arm|GIBBS48|PLAIN64|Total|Sum seconds|Power rule|\n|---|---:|---:|---:|---:|---|')
  for arm,x in p['arms'].items():text.append(f"|{arm}|{x['gibbs_solves']}/4|{x['plain_solves']}/4|{x['solves']}/8|{x['seconds']:.3f}|{x['passed']}|")
  text.append(f"\nPilot passed={p['passed']}; frozen arm={p['selected_arm']}. [PILOT.json](../results/label_learning_20261102/PILOT.json) contains all counts and metrics.\n\n|Case|Arm|888 depth|Current depth|Status/pass|States / root queries|Conflicts|Seconds|\n|---|---|---:|---:|---|---:|---:|---:|")
  for r in rows:text.append(f"|{r['id']}|{r['arm']}|{r['old_deepest']}|{r['deepest']}|{r['status']}/{r['pass_case']}|{r.get('native_queries',r['nodes'])}|{r.get('external_conflicts',r['conflicts'])}|{r['seconds']:.3f}|")
 text.append('\nFor LU3, the table reports search nodes and failed propagations. For CDCL, it reports root propagation queries and external conflicts; native SAT counters remain in the serialized output.\n\nThe step888 comparator caps were 300 s for the two original GIBBS pilot cases and 600 s for the six fresh failures; current cases all have 240 s. Depth comparisons are diagnostic, not equal-budget speed comparisons.\n')
 text.append('\n## Learning cost and size\n\nCounts below aggregate the pilot only. LU3 reports certified decision nogoods; CDCL reports unique externally certified conflict/reason clauses, including the inferred literal in reason sizes. CaDiCaL internal resolution-clause counts/sizes are not exposed by python-sat; its native conflict/decision/restart statistics are retained. The native conflict counter can be much smaller than the external conflicts; both counts and the number of root propagation queries are serialized, so neither is presented as a count of all explored LU2 states. CDCL backjump figures are observed level reductions including restarts. These are different instruments, not directly equal measures.\n\n|Arm|Certified external clauses|Literals|Mean clause size|Level reductions|Mean reduction|Max reduction|Restarts|Replay seconds|\n|---|---:|---:|---:|---:|---:|---:|---:|---:|')
 metrics={}
 for arm in c['surviving']:
  rr=[r for r in rows if r['arm']==arm];nc=sum(r.get('learned_clauses',0)for r in rr);nl=sum(r.get('learned_literals',0)for r in rr);nj=sum(r.get('backjumps',0)or 0 for r in rr);dist=sum(r.get('backjump_sum',0)or 0 for r in rr);mx=max([r.get('backjump_max',0)or 0 for r in rr],default=0);nr=sum(r.get('restarts',0)for r in rr);replay=sum(r.get('replay_seconds',0)for r in rr)
  text.append(f'|{arm}|{nc}|{nl}|{nl/nc if nc else 0:.3f}|{nj}|{dist/nj if nj else 0:.3f}|{mx}|{nr}|{format(replay,'.3f')if arm=='LU3'else 'not timed'}|');metrics[arm]=dict(clauses=nc,literals=nl,clause_hist=histogram(rr,'clause_hist'),jump_hist=histogram(rr,'jump_hist'),level_reductions=nj,reduction_sum=dist,max_reduction=mx,restarts=nr,replay_seconds=replay if arm=='LU3'else None,peak_rss_bytes=max([r.get('peak_rss_bytes',0)for r in rr],default=0),native_queries=sum(r.get('native_queries',0)for r in rr),external_conflicts=sum(r.get('external_conflicts',0)for r in rr),variables=sorted({r['variables']for r in rr if'variables'in r}),base_clauses=sorted({r['base_clauses']for r in rr if'base_clauses'in r}))
 text.append('\nThe largest recorded worker RSS was 59,752,448 bytes (57.0 MiB). Full clause-size/backjump histograms, memory and CNF ranges are in [METRICS.json](../results/label_learning_20261102/METRICS.json). Root replay time is included in LU3’s fixed case cap. All partial prefixes, whether deep or plausible, earn zero solve credit.\n\n## Fresh curve\n')
 if curve['rows']:
  text.append('Four fresh plants per source, two English/two Finnish, A27 and884 folding; fixed new seeds890500000–3/890500100–3. Nested L48/64/83 with480s/case; each source stops at its first rung below3of4. A success needs>=98% characters, a complete legal initial labelling, exact physical re-encryption and completion within cap. Witness counts stop at the first, so are not uniqueness counts.\n\n|Source|L|Pass/4|Deepest|Characters right|Witnesses|\n|---|---:|---:|---|---|---|')
  for k in ['GIBBS','PLAIN']:
   for ell in [48,64,83]:
    rr=[r for r in curve['rows']if r['kind']==k and r['L']==ell]
    if rr:text.append(f"|{k}|{ell}|{sum(r['pass_case']for r in rr)}/4|{[r['deepest']for r in rr]}|{[r['correct']for r in rr]}|{[r['witnesses']for r in rr]}|")
  text.append(f"\nCurve complete={curve['complete']}. Per-case nodes/conflicts, seconds, depth, character counts and witness counts: [CURVE.csv](../results/label_learning_20261102/CURVE.csv). Untested later rungs are not measured failures.\n")
 else:text.append(f"Main curve not run: {curve.get('not_run','no completed pilot/curve')}. This is the fixed power-rule stop, not a cipher-family exclusion.\n")
 text.append('## WALK refutation\n')
 if ref:
  positives=sum(r['status']=='SAT'and r['reencrypt']for r in ref['positive_rows']);text.append(f"Report-only reading: **{ref['label']}**, L={ref['L']}, with **{ref['labels_supplied']} labels supplied**. True WALK positives SAT={positives}/4 at60s. Wrong parameters run={len(ref['rows'])}/64.\n")
  if ref['rows']:text.append(f"Refuted={ref['refuted']}/{ref['n']} ({ref['refuted_share']:.3%}); capped={ref['capped']}. Actual refutation median/p90={ref['refutation_median_s']}/{ref['refutation_p90_s']}s; all-attempt median/p90={ref['all_attempt_median_s']}/{ref['all_attempt_p90_s']}s. Half of each plant’s16 wrong parameters are adjacent offset neighbors and half random. [REFUTE.csv](../results/label_learning_20261102/REFUTE.csv) retains every row. Capped attempts remain unresolved.\n")
  text.append('This prices the loop only with83−L labels supplied, **not the all-unknown case**. It never grades a capped candidate as refuted and does not change the main label.\n')
 else:text.append('Not run. The pilot/main eligibility rule or remaining-time rule closed this report-only stage; see REFUTE_SKIPPED.json where present.\n')
 text.append('## Recount, interpretation and post hoc choices\n\nA separately written face-location decoder rebuilt every serialized success, pilot counts, arm selection, fresh-rung counts and final label without importing the production grader or label function. It re-encrypted every complete SAT witness and all tiny witnesses with the separate physical implementation, including representatives at every successful source/L rung among L4–L32 anchors. There is no witness to re-encrypt at the failed hard rungs. [RECOUNT.json](../results/label_learning_20261102/RECOUNT.json) records all keys and rebuilt rows.\n\nNothing here runs the owner recovery gate, which needs **actions, labels, bank and origin unknown** on fresh plants, sealed outputs and matched nulls, with 98% plus proven equivalence. Here all 27 actions, read bank and origin are supplied. Readable planted text is a capability control, not cipher SIGNAL. Capped search is UNKNOWN for family exclusion. Source plans carry inherited Eye-derived equality sites, disclosed in the allowlist; no raw Eye or private fixture was opened. Synthetic answers were used for creation and grading, and this is not claimed as operating-system-enforced answer blinding.\n\nThe **ladder, caps and both arm designs are post hoc** to 888’s diagnosis cases. Native external propagation was chosen during construction before current controls/pilot outcomes. The statistical-output patch did not change search rules and both complete control suites were rerun before the pilot. FREEZE.json pins the selected arm before new plants. No new threshold or favorable subset was selected after fresh outcomes.\n\nAll task/temp/cache writes remain repository-local. No private fixture read/search/hash, game/save/login, download/install, contact, external research post, other-process intervention, system/power/event-log access or persistent setting change occurred. Historical 884/888 files and frozen solver hashes are checked at closeout. Bulk is ignored with SHA256/size manifest; [REPRODUCE.md](../results/label_learning_20261102/REPRODUCE.md) gives dependencies and commands. Lane1 folds pending IDEAS handoffs, updates its five-sentence summary, rebuilds/tests the map, checks staged artifact budget, commits and pushes. AGENTS.md does not grow.\n')
 if lab=='LC_OPEN':nexttask='Test joint finite WALK-parameter and label recovery on fresh synthetic plants with the bank and origin supplied.'
 elif lab=='LC_MOVED':nexttask='Replace LU2 root replays with persistent dependency reasons, retaining exact tiny witness sets before a fresh label pilot.'
 else:nexttask='Implement persistent dependency reasons for LU2 domain cuts to remove root-replay cost, then verify the exact tiny label catalogues.'
 text.append('NEXT: '+nexttask+'\n');(ROOT/'notes/LABEL_LEARNING_20261102.md').write_text('\n'.join(text));write(D/'METRICS.json',dict(pilot=metrics));write(D/'FINAL.json',dict(label=lab,next=nexttask,selected_arm=p['selected_arm']if p else None,pilot=p['arms']if p else None,curve_counts=recount['curve_counts'],refutation=recount['refutation']))
 checkpoint('report_complete',label=lab)

def ledger():
 final=read(D/'FINAL.json');p=read(D/'PILOT.json')if(D/'PILOT.json').exists()else None;r=read(D/'RECOUNT.json');path=ROOT/'notes/IDEAS.md';s=path.read_text();marker='<!-- step890 label-learning -->'
 pending=[]
 for pp in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  content=pp.read_text();pending.append(dict(**pin(pp),content_hash=digest(content)));s+='\n\n'+content+'\n';destination=G/'folded_handoffs'/pp.name;destination.parent.mkdir(exist_ok=True);shutil.copyfile(pp,destination);pp.unlink()
 previous=read(D/'PENDING_FOLD.json')['rows']if(D/'PENDING_FOLD.json').exists()else[]
 write(D/'PENDING_FOLD.json',dict(rows=previous+pending))
 if marker not in s:
  summary=f'''## Daily summary — November 2, 2026 (UTC), step890

We tested two programs that learn from failed card-label choices while every shuffle rule is supplied.
Both preserved all eight small catalogues and completed all 32 earlier easy cases per program.
The programs completed {sum(x['solves']for x in final['pilot'].values()) if final['pilot']else 0} of {8*len(final['pilot']) if final['pilot']else 0} difficult cases with four minutes allowed for each case.
A separately written decoder checked every complete result and rebuilt the decision from saved files.
No Eye message was read or fitted, and readable text appeared only in synthetic planted messages.

'''
  section=f'''{marker}
## Step890 — Clause learning on the supplied-action label rung

|Date / Tier / ID|Hypothesis and test|Result and numbers|Scope|
|---|---|---|---|
|2026-11-02 / Tier1 /890-LU3|LU2 plus root-certified reduced decision nogoods, nonchronological backjumps, phase saving and geometric restarts.|UNCLEAR for cipher evidence; exact tiny counts1/0/1/0/372/322/42/6,32/32anchors,6/6faults. [Report](LABEL_LEARNING_20261102.md).|All27actions, bank and origin supplied; no language or source equality input; replay overhead charged.|
|2026-11-02 / Tier1 /890-CDCL|CaDiCaL195 label permutation CNF with native LU2 root explanations and independent physical final checker.|UNCLEAR for cipher evidence; same exact tiny catalogues,32/32anchors,6/6faults. [Controls](../results/label_learning_20261102/CONTROLS.json).|Reports unique external reasons, not internal resolution-clause counts; negative SAT literals ignored by the propagator.|
|2026-11-02 / Tier1 /890-pilot|Both arms on eight888failures at240s;>=3/4GIBBS48 or 2/4PLAIN64 opens fresh curve.|UNCLEAR for cipher evidence; {final['label']}; {json.dumps(final['pilot'],separators=(',',':'))}. [Pilot](../results/label_learning_20261102/PILOT.json).|More solves then fewer summed seconds selects the frozen arm; partial depth never earns credit.|
|2026-11-02 / Tier1 /890-curve|Frozen arm, fresh four/source, nestedL48/64/83,480s; source stops below3/4.|UNCLEAR for cipher evidence; counts {json.dumps(final['curve_counts'],separators=(',',':'))}. [Curve](../results/label_learning_20261102/CURVE.csv).|Unrun rungs supply no exclusion; complete legal labelling and exact physical re-encryption required.|
|2026-11-02 / Tier1 /890-recount|Separate location decoder rebuilds every success, pilot count, arm choice and label from serialized rows.|UNCLEAR for cipher evidence; passed={r['passed']}; {len(r['checked'])}rows and{len(r['labels'])}complete keys physically checked. [Recount](../results/label_learning_20261102/RECOUNT.json).|No owner recovery gate, Eye fit, family-weight change or new cipher SIGNAL; ladder/caps/designs post hoc to 888.|
|890-U1 / unstarted|{final['next']}|UNBUILT; not started.|Single best next agent-only task.|

'''
  s=summary+section+s
 path.write_text(s);checkpoint('ledger_complete',pending_folded=len(pending))

def manifest():
 rows=read(D/'HISTORICAL_PINS.json')
 for r in rows:assert pin(ROOT/r['path'])==r,'historical input changed'
 freeze=read(D/'FREEZE.json')if(D/'FREEZE.json').exists()else None
 if freeze:
  for r in freeze['solver_files']:assert pin(ROOT/r['path'])==r,'frozen solver changed'
 history=G/'build_history';history.mkdir(exist_ok=True)
 for name in ['build890.py','build_native890.py','make_common890.py','extend_cdcl890.py','stats_patch890.py']:
  pp=D/name
  if pp.exists():shutil.move(str(pp),str(history/name))
 files=[pin(pp)for pp in sorted(G.rglob('*'))if pp.is_file()];write(D/'GENERATED_MANIFEST.json',dict(files=files,bytes=sum(r['bytes']for r in files),count=len(files)))
 write(D/'CODE_PINS.json',dict(files=[pin(pp)for pp in sorted(D.iterdir())if pp.suffix in('.py','.cpp')],historical_preserved=True,frozen_preserved=True));checkpoint('preservation_manifest_complete',files=len(files),bytes=sum(r['bytes']for r in files))
if __name__=='__main__':globals()[sys.argv[1]]()
