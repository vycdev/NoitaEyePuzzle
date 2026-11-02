"""Build compact report, stop receipts, ledger row and manifest from saved receipts."""
import hashlib,json,pathlib,sys
import study906 as s
P=s.P;G=s.G;ROOT=P.parents[1]
NEXT='Audit the supplied-tree G3L control against 892 by language and book under a frozen fresh-control protocol before reopening the factorial.'
def pct(x):return f'{100*x:.4f}%'
def run():
 s.clock('stage3_not_run',reason='fixed stage2 pilot FAILED_CONTROL stop; no law declaration, census, selection or confirmation')
 s.clock('closeout_before')
 pilot=json.loads((P/'PILOT.json').read_text());audit=json.loads((P/'RECOUNT.json').read_text());assert pilot['label']=='FAILED_CONTROL' and audit['status']=='PASS'
 lines=['# Opening depth versus tree shape — step906','', '**FAILED_CONTROL.** No readable unknown plaintext appeared or was sought. The mandatory pilot failed the supplied-tree G3L agreement and the fresh G3L corner separation. The task explicitly says to stop on that result, so the main factorial and all deep-trunk law stages are NOT_RUN. This is a completed control stop, not a missing-input or implementation blocker. No factorial attribution label, genealogy-law tree price, forecast or confirmation share is estimated.','', 'The supplied G3L corner is 27/256 (10.5469%) versus 892’s 354/2048 (17.2852%): two-sided pooled p=0.0062182564, below the required .01. Fresh G3L corners are 27/256 versus 10/256, p=0.0037127262, above the required .001. The other four required comparisons pass. Numerical controls were not repaired, reseeded or regraded.','', '## Pilot, with language strata','', 'These are the **pilot only**, not the requested 1024-block main. Every pooled denominator is 256; EN/FI denominators are 128 each. “Tree supplied” means the whole tree; component supply is shown separately. The frontier rule is supplied in every arm.','', '|Topology / depths|Whole tree supplied?|Topology / depths supplied?|Source|Pooled|English|Finnish|','|---|---|---|---|---|---|---|']
 for cell in s.CELLS:
  for source in s.SOURCES:
   v=pilot['tables'][cell+':'+source];langs=v['languages']
   part=lambda c,n:f'{c}/{n} ({pct(c/n)})'
   lines.append('|'+cell.replace('TGEN','GEN').replace('TEYE','EYE').replace('_DGEN',' / GEN').replace('_DEYE',' / EYE')+'|'+('yes' if v['tree_supplied'] else 'no')+'|'+('yes' if v['topology_supplied'] else 'no')+' / '+('yes' if v['depths_supplied'] else 'no')+'|'+source+'|'+part(v['MAPW'],256)+'|'+part(langs['en']['MAPW'],128)+'|'+part(langs['fi']['MAPW'],128)+'|')
 lines+=['','**Factorial attribution: NOT_GRADED for both C1 and G3L; step label FAILED_CONTROL.** The pilot’s larger share under supplied topology does not earn TOPOLOGY_CARRIES or any other main-study attribution. No planner weights are applied.','', '## All required positive comparisons','', '|Source|Control|Tree supplied?|Two-sided p|Requirement|Outcome|','|---|---|---|---|---|---|']
 for c in pilot['controls']:
  supplied={'892_supplied':'yes','893_mu12':'no','fresh_corners_differ':'one yes, one no'}[c['control']]
  lines.append(f"|{c['source']}|{c['control']}|{supplied}|{c['p']:.10g}|"+('p < .001' if c['control']=='fresh_corners_differ' else 'p ≥ .01')+'|'+('PASS' if c['pass_control'] else 'FAIL')+'|')
 lines+=['','The GL_COPY_mu12 C1 reference is 893’s 87/2048 confirmation. Its G3L confirmation selected mu06, so the mu12 comparison correctly uses the committed mu12 selection 24/1024. That selection provenance is explicit; no mu06 result is mislabeled mu12. The low corner comparison is a calibration check, not a fresh estimate of the selected optimum.','', '## Pilot first failures','', 'Counts follow the frozen order; this ordering is descriptive rather than causal. Whole-tree supply and language splits appear in the pilot table above; full marginal failures are in PILOT.json.','', '|Cell / source|Tree supplied?|M|R|J|Largest|Unused|Confinement|Pass|','|---|---|---:|---:|---:|---:|---:|---:|---:|']
 for cell in s.CELLS:
  for source in s.SOURCES:
   v=pilot['tables'][cell+':'+source];f=v['first_failure']
   lines.append('|'+cell+':'+source+'|'+('yes' if v['tree_supplied'] else 'no')+'|'+ '|'.join(str(f.get(k,0)) for k in ['M','R','J','largest','unused','confinement','PASS'])+'|')
 lines+=['','## Frozen crossing and construction record','', 'Before text draws, PROTOCOL.md froze depth-rank transport. Crossed trees keep all clades and fork multiplicities. Five supplied depths are linearly interpolated at ranks when the target has a different internal-node count; the reverse crossing interpolates one unconditional GL_COPY_mu12 depth vector onto the five supplied internal nodes. Parent+1 and descendant-length caps preserve nesting. This is an explicit interpolation convention, not literal equality of unequal-size multisets. GEN/GEN and EYE/EYE do not use this crossing adapter.','', 'Pins compare byte-exact copies and all required suffix factory, null-packer, schedule, rejection and MAPW AST bodies. One pre-number construction repair switched the runtime to 893’s byte-exact renderer: 892’s original root is hardcoded to two characters, whereas 893 uses the drawn root depth. All requested suffix/counter bodies remain identical to 892. The initial failed index0 produced no completed row; replacement namespaces are factorial_pilot_r1 and factorial_main_r1. See REPAIRS.md.','', 'A validation-fixture correction made the dropped-fork mutant satisfy every weakened prefix-only check while violating an exact fork; the earlier receipt is preserved. This changed no source draw, metric, seed, comparison or scientific label.','', '## Validation and stop receipts','', f'The independent C++ start-pair scanner and graph BFS recount **all {audit["recounted_pilot_rows"]} pilot blocks**, exceeding the required 16 per cell, plus **{audit["recounted_structural_null_controls"]} paired structural-null validation controls**. Complete maximal windows, every scalar metric and full class histograms agree. The separate LCP/frontier audit verifies all 36 exact pair relations per block, lengths, supplied/generated provenance, language/book metadata and null prefix/suffix conservation. All 14 hand controls pass. All eight pilot tables and the FAILED_CONTROL decision are rebuilt from saved rows. No confirmation exists, so “every confirmation pass row” has denominator zero.','', 'Wrong tree, dropped fork inequality, mislabelled language and parent-as-null leakage all reach FAILED_CONTROL through the same final-label function. The dropped-inequality fixture is accepted by its weakened builder before the independent check rejects it. The 128 null controls are instrument validation, not a substitute for the unrun 2048-null confirmation.','', 'FACTORIAL.json records NOT_RUN_MAIN and retains the pilot tables. TREE_CENSUS.json, SELECTION.json and CONFIRMATION.json explicitly record the stopping rule; all have zero new-law trees/blocks. GENEALOGY_LAWS906.md records that no new family was declared or tested. The exact new-law TREE_CARD prices, selection shares, confirmation shares and factorial-mixture forecasts are unmeasured. The failure is the task’s mandatory stage2 gate, not unavailable public data or a helper left unbuilt.','', '## Scope and housekeeping','', 'Start UTC 2026-11-02T13:42:33Z; 12600-second measured-awake cap, conservatively charged by UTC on the owner-described never-sleeping Mac. CLOCK.jsonl has start, before/complete stage checkpoints and the stage3 stop. Pins completed after 250.94 seconds, inside the 20-minute limit. All research ran serially with numerical libraries restricted to one thread; compiler and own helper sessions finish. All new caches, temporary files and bulk are repository-local generated/.','', 'No raw Eye input read/hash, data/derived/messages.json access, private fixture/historical answer, game/saves/login, downloads, installs, contacts, external research post, other-process intervention, power/event logs or settings changes occurred. The 903/904 result directories were neither read nor written. Their ready pending summaries were folded into IDEAS with their labels preserved; receipt hashes appear in LEDGER_FOLDS.json. The owner 98% plus proven-equivalence gate is unchanged and unused.','', 'A positive here would not test the late card. The frontier rule, MAPW clauses and nine lengths remain Eye-exposed. The present failed control supplies no cipher SIGNAL, family exclusion, recovery credit, unknown readable text or automatic weight change.','', '[Protocol](../results/opening_depth_map_20261102/PROTOCOL.md), [pins](../results/opening_depth_map_20261102/PINS.json), [pilot](../results/opening_depth_map_20261102/PILOT.json), [independent recount](../results/opening_depth_map_20261102/RECOUNT.json), [reproduction](../results/opening_depth_map_20261102/REPRODUCE.md).','', 'NEXT: '+NEXT]
 (ROOT/'notes/OPENING_DEPTH_MAP_20261102.md').write_text('\n'.join(lines)+'\n')
 # Only this step's prepend is generated; prior ledger text, including folded labels, is preserved.
 ledger=ROOT/'notes/IDEAS.md';text=ledger.read_text()
 text=text.replace('[Detailed report](../RECORD_WINDOW_REDTEAM3_20261102.md)','[Detailed report](RECORD_WINDOW_REDTEAM3_20261102.md)')
 if '<!-- step906 opening-depth -->' not in text:
  header='''## Daily summary — November 2, 2026 (UTC), step906

The opening-tree study stopped because a required comparison failed.
We tested 2,048 groups of artificial messages made from public English and Finnish books.
One fully supplied-tree recipe passed the repeat-pattern test in only 27 of 256 groups, below the earlier comparison.
A separate implementation reproduced every saved count, and all four deliberately broken examples were caught.
No readable unknown text appeared, and the larger study and new family tests remain unrun under the stated stopping rule.

<!-- step906 opening-depth -->
## Step906 — Opening depth versus tree shape

|Date / Tier / ID|Hypothesis and test|Result and numbers|Scope|
|---|---|---|---|
|2026-11-02 / Tier1 /906-pins|Copy 892 factories/counter and 893 genealogy/card unchanged.|Byte/AST pins pass; 250.94 seconds. One pre-number root-renderer correction uses byte-exact 893 renderer.|Synthetic/public books only; [report](OPENING_DEPTH_MAP_20261102.md).|
|2026-11-02 / Tier1 /906-factorial|Cross generated/supplied topology and depths, pilot256/cell/source.|C1 counts GEN/GEN14, GEN/EYE13, EYE/GEN36, EYE/EYE46; G3L10/11/51/27. G3L agreement p=.0062182564, gap p=.0037127262.|FAILED_CONTROL; no main or attribution label; EN/FI beside pooled in report.|
|2026-11-02 / Tier1 /906-validation|Independent recount and four final-path faults.|2048 pilot+128 null controls exact;14 hand controls;4/4 faults caught; saved tables and FAILED_CONTROL rebuilt.|Validation PASS does not override failed scientific controls.|
|2026-11-02 / Tier1 /906-laws|Test new deep-trunk laws only after factorial control pass.|0 new-law trees;0 selection/confirmation blocks; prices/shares/forecasts unmeasured.|NOT_RUN: mandatory FAILED_CONTROL stop; no weight, SIGNAL or recovery credit.|
|906-U1 / unstarted|'''+NEXT+'''|UNSTARTED.|Single next agent-only task.|

'''
  ledger.write_text(header+text)
 folds=json.loads((P/'LEDGER_FOLDS.json').read_text());more=[]
 for f in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  raw=f.read_bytes();sha=hashlib.sha256(raw).hexdigest();more.append(dict(path=str(f.relative_to(ROOT)),sha256=sha))
  with ledger.open('a') as h:h.write('\n\n<!-- step906 pending '+sha+' -->\n## Ready handoff folded by step906: '+f.name+'\n\nOriginal SHA256 `'+sha+'`; labels preserved administratively without replay.\n\n'+raw.decode().replace('(../','(')+'\n')
  f.unlink()
 folds['at_closeout'].extend(more);s.write('LEDGER_FOLDS.json',folds)
 # Update existing source-study node, avoiding a new calibration branch.
 mp=ROOT/'data/research-map.json';data=json.loads(mp.read_text());n=next(x for x in data['nodes'] if x['id']=='k0-source-side-lateness')
 brief='Step906 opening-depth factorial: FAILED_CONTROL; 2048 public-book/synthetic pilot blocks, C1 corners14/46 and G3L10/27 of256. Supplied G3L p=.0062182564 versus892; fresh G3L corner p=.0037127262 misses .001. All2048 pilot rows plus128 null controls independently exact,4/4 faults caught. No main, new-law tree census, selection or confirmation; no depth/topology attribution, tree price or family weight.'
 if not any('Step906 opening-depth' in x['summary'] for x in data['history']):data['history'].insert(0,dict(date='2026-11-02',summary=brief+' Pending903/904 handoffs administratively folded with labels preserved; no read of their result directories or replay.'))
 if 'Step906 opening-depth' not in n['observed']:
  n['observed']+=' '+brief;n['limits']+=' Step906 retains the mandatory pilot stop; language strata and exact component-supply flags are reported. The late card is untested and the frontier/MAPW/lengths remain exposed.'
  n['evidence'].extend([dict(path='notes/OPENING_DEPTH_MAP_20261102.md',label='Step906 opening-depth factorial: failed pilot controls, no new-law study'),dict(path='results/opening_depth_map_20261102/RECOUNT.json',label='Step906 all saved pilot rows and four final-path fault checks')])
 mp.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
 s.write('FINAL_LABEL.json',dict(label='FAILED_CONTROL',factorial_attribution={'C1':'NOT_GRADED','G3L':'NOT_GRADED'},control_failure=pilot['controls'],recount_status=audit['status'],deep_trunk_laws='NOT_RUN',readable_unknown_text=0,raw_eye_reads=0,weights_applied=False))
 manifest=[]
 for f in sorted(G.rglob('*')):
  if f.is_file():
   raw=f.read_bytes();manifest.append(dict(path=str(f.relative_to(P)),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
 s.write('GENERATED_MANIFEST.json',dict(files=manifest,total_bytes=sum(x['bytes'] for x in manifest)))
 s.clock('closeout_report_complete',label='FAILED_CONTROL',new_laws=0,new_law_trees=0)
if __name__=='__main__':run()
