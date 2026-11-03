"""Metadata-only freshness closeout, compact receipts and task report."""
from m68c982_common import *
from m68c982_freshness import remote_lists,metadata

def freshness():
 boundary('4 closeout source freshness begin');fresh=load(OUT/'FRESHNESS982.json');sources=[];collisions=[]
 for path in remote_lists():
  raw=subprocess.run(['git','show','origin/main:'+path],capture_output=True,check=True).stdout;ids,hashes=metadata(json.loads(raw));sources.append(dict(path=path,sha256=hashlib.sha256(raw).hexdigest(),ids=sorted(ids),hashes=sorted(hashes)))
  for A,books in fresh['chosen'].items():
   for book in books:
    overlap=set(n[k]for n in book['normalized'].values()for k in['sha256','collapsed_sha256'])&hashes
    if book['book']in ids or overlap:collisions.append(dict(A=int(A),book=book['book'],source=path,id_collision=book['book']in ids,hash_collisions=sorted(overlap)))
 save(OUT/'FRESHNESS_CLOSE982.json',dict(status='UNCREDITED'if collisions else'PASS',remote_source_lists=sources,collisions=collisions,affected_alphabets=sorted(set(c['A']for c in collisions)),rule=load(OUT/'FRESHNESS_RULE982.json')['rule'],utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 boundary('4 closeout freshness checkpoint')

def finish():
 boundary('4 report begin');cells=load(OUT/'CELLS982.json')if(OUT/'CELLS982.json').exists()else[];recount=load(OUT/'RECOUNT982.json');fresh=load(OUT/'FRESHNESS_CLOSE982.json');freeze=load(OUT/'FREEZE982.json');calls=[json.loads(s)for s in(GEN/'CALLS982.jsonl').read_text().splitlines()]if(GEN/'CALLS982.jsonl').exists()else[]
 cost={}
 for cell in freeze['order']:
  name=f"{cell['rule']}_A{cell['A']}";rs=[r for r in calls if r['cell']==name];durations=[r['wall_seconds']for r in rs];cost[name]=dict(calls=len(rs),wall_seconds=sum(durations),mean_seconds=sum(durations)/len(rs)if rs else None,caps=sum(not r['exhaustive']for r in rs),maximum_seconds=max(durations)if rs else None)
 remain=[c for c in freeze['order']if not any(r['gate']['cell']==f"{c['rule']}_A{c['A']}"for r in cells)]
 save(OUT/'REQUEST_DRAFT_982.json',dict(status='DRAFT_NOT_SUBMITTED',remaining=remain,measured_per_call_costs=cost,reason='Frozen resource/cell-start rules; no job submitted',frozen_start_cutoff_utc='2026-11-03T21:35:21Z',frozen_awake_deadline_utc='2026-11-03T22:30:21Z'))
 credits={r['gate']['cell']:('UNCREDITED'if int(r['gate']['cell'].rsplit('A',1)[1])in fresh['affected_alphabets']else'RETAINED')for r in cells};save(OUT/'CREDIT982.json',credits)
 counts=recount['counts'];gate_passes=sum(r['gate']['label']=='GATE_PASSES'for r in cells);gate_fails=len(cells)-gate_passes;plants=sum(r['gate']['recovered']for r in cells);observed_plants=sum(r['gate'].get('plaintext_recovered',r['gate']['recovered'])for r in cells);plant_count=4*len(cells);eyes=[r['eye']for r in cells if r['eye']];wrong=sum(r['gate']['wrong_keys']for r in cells);nullkeys=sum(r['gate']['null_keys']for r in cells);awake=(time.time()-START)/60;machine=used()/60
 summary=dict(cells_started=len(set(r['cell']for r in calls)),cells_completed=len(cells),gate_passes=gate_passes,gate_fails=gate_fails,plants_recovered=plants,plants_total=plant_count,wrong_entry_keys=wrong,gate_null_keys=nullkeys,eye_results=eyes,caps=counts.get('caps',0),calls=counts.get('calls',0),machine_minutes=machine,awake_minutes=awake,freshness_status=fresh['status'])
 summary['observed_plaintext_recoveries']=observed_plants;summary['exhaustive_successful_plants']=plants
 summary['credited_gate_passes']=sum(r['gate']['label']=='GATE_PASSES'and credits[r['gate']['cell']]=='RETAINED'for r in cells);summary['cell_credit']=credits
 save(OUT/'SUMMARY982.json',summary)
 lines=['# Marathon68 completion, step982 —2026-11-03','',f'Start UTC2026-11-03T18:30:21Z. Frozen protocol commit {load(OUT/"PUSHED982.json")["commit"]}. One serial numerical worker; long-job status checked read-only. No long-job files or other processes were touched.','',f'Freshness: {fresh["status"]}. The eight gate books are '+', '.join(str(b['book'])for books in load(OUT/'FRESHNESS982.json')['chosen'].values()for b in books)+'. Exclusion inventory and exact normalized/whitespace-collapsed hashes are in FRESHNESS982.json; closeout fetched979/981 metadata only. Credit status is explicit per cell; any affected Eye label is an uncredited observation.','',f'{len(cells)} complete cells: {gate_passes} gate passes and {gate_fails} gate failures; {observed_plants}/{plant_count} plants emitted exact1027-character plaintexts; {plants}/{plant_count} were successful exhaustive recoveries. Every emitted hidden-entry witness met the threshold in those recovered cases. Wrong-entry keys {wrong}; gate-null keys {nullkeys}. Total {counts.get("calls",0)} searches,{counts.get("caps",0)} caps. Machine {machine:.3f} minutes; awake {awake:.3f} minutes at report checkpoint.','', '| Cell | Gate | Exhaustive plant successes | Correct minimums | Wrong/null keys | Caps | Eye |','|---|---|---:|---|---|---:|---|']
 for row in cells:
  g=row['gate'];e=row['eye'];lines.append(f"| {g['cell']} | {g['label']} ({credits[g['cell']]}) | {g['recovered']}/4 | {g['correct_minimums']} | {g['wrong_keys']}/{g['null_keys']} | {g['caps']} | {e['label']if e else'NOT_RUN'} |")
 lines+=['','The raw controller incorrectly rejected any true-entry cap, even on a fourth failed plant. Independent OWNER_GATE982 receipts apply the original predeclared owner3/4 rule and retain the original raw grader bytes. The correction did not change search settings, seeds, inputs or outputs. Newly authorized Eye calls were performed serially after the first controller finished; this delayed those calls beyond the requested immediate per-cell order. GRADER_CORRECTION982.md records this implementation and prose-ambiguity correction explicitly.']
 lines+=['','Each gate searches all 2000 fixed real entries/plant and two 500-entry null samples/plant, including the hidden entry. Every call has60 seconds. All 12,000 output files per complete gate are sealed before grading. Synthetic keys and residual differences replay through unchanged972 supplied-key backward paths and independent949-spec card-position encryption. The independent recount imports no search code, verifies every input/output hash, every emitted key, and every null certificate by deterministic builder replay plus direct framing/histogram checks.','', 'The source construction freezes the980 menu prefixes and fills the remainder of the969 six-history18-copy quotient with public-book characters. These are conditioned forms with artificial copied-field, menu/book and fork seams; they are not a claim that a complete1,027-character plant is a continuous book passage. All18 copied ciphertext patterns with context and 36 exact opening forks are certified before search.','', 'Frozen controls and null/cap rules are stricter than readability alone. A capped search is unresolved. Any wrong-entry or null key blocks the gate. A failed gate gives no cipher-family exclusion. Every Eye run uses the unchanged980 menu and S* projection exactly once.','']
 for row in cells:
  g=row['gate']
  if g['reasons']:lines.append(g['cell']+' failing conditions: '+ '; '.join(g['reasons'])+'.')
 if not any(e.get('real_keys',0)or e.get('decoy_null_keys',0)for e in eyes):lines+=['','No readable Eye text appeared. No Eye key was emitted.']
 lines+=['','Remaining cells and measured call costs are in REQUEST_DRAFT_982.json; it is unsubmitted. Bulk per-call inputs/outputs, source books, answers, seals and the full machine ledger remain under ignored generated/, with a per-file SHA manifest and a compact committed manifest commitment.','', 'Scope: task-owned files only; shared ledger/map/README/AGENTS unchanged. No private fixture, historical Eye answer, game, login, external post, settings change, other-clone write, forbidden in-flight research artifact, or long-job intervention. Initial978 source-file display included non-source protocol fields before filtering; no978 plaintexts or fitted outputs were opened. Subsequent978 and979/981 processing was metadata-only.','', 'Reproduce: run m68c982_setup.py, m68c982_freshness.py, m68c982_freeze.py in a fresh task checkout; push protocol before running m68c982_run.py; then m68c982_sourceaudit.py, m68c982_adjudicate.py, m68c982_adjudicate.py eyes, m68c982_recount_final.py and m68c982_close.py. The original pushed freeze, rather than a rerun date, defines the credited source/seed/menu experiment.','']
 (ROOT/'notes/MARATHON68_COMPLETION_20261103.md').write_text('\n'.join(lines))
 pending=[f'The frozen menu gates completed {len(cells)} cells and emitted exact planted puzzle texts in {observed_plants} of {plant_count} cases, with {plants} exhaustive plant successes. No readable Eye text appeared; the completed gates and single Eye runs are listed in the linked report.','', '| Tier | Hypothesis | Expected observation | Test | Result | Numerical receipt |','|---|---|---|---|---|---|']
 for row in cells:
  g=row['gate'];e=row['eye'];pending.append(f"|1|980 free-naming menu {g['cell']} at frozen S* identifies a readable Eye form|Fresh plants pass and Eye real entry yields a legal readable decoder|4plants/all 2000 +8nulls/500; passing cells2000real+200decoy+4nulls/1000|{'NOTHING'if e and e['label']=='EYE_EMPTY'else'UNCLEAR'}|{g['label']};{g['recovered']}/4;wrong/null keys {g['wrong_keys']}/{g['null_keys']};caps{g['caps']};Eye{e['label']if e else'NOT_RUN'};[report](../MARATHON68_COMPLETION_20261103.md)|")
 (ROOT/'notes/pending/step982_IDEAS_ROWS.md').write_text('\n'.join(pending)+'\n')
 certpath=OUT/'CERTIFICATES982.jsonl'
 if certpath.exists():
  raw=certpath.read_bytes();(GEN/'CERTIFICATES982_FULL.jsonl').write_bytes(raw);certrows=[json.loads(x)for x in raw.splitlines()];nonempty=[x for x in certrows if x['witnesses']]
  certpath.write_text(''.join(json.dumps(x)+'\n'for x in nonempty));save(OUT/'CERTIFICATE_INDEX982.json',dict(full_path=str((GEN/'CERTIFICATES982_FULL.jsonl').relative_to(ROOT)),sha256=sha(GEN/'CERTIFICATES982_FULL.jsonl'),records=len(certrows),nonempty_records=len(nonempty)))
 # Preserve full ledger, compact only this task's tracked copy by semantic group.
 ledger=(OUT/'MACHINE982.jsonl').read_bytes();(GEN/'MACHINE982_FULL.jsonl').write_bytes(ledger);totals={}
 for r in map(json.loads,ledger.splitlines()):
  name=r['name'];group=next((c for c in cost if c in name),name if not name.startswith('EYE_')else'Eye_other');totals[group]=totals.get(group,0)+r['wall_seconds']
 (OUT/'MACHINE982.jsonl').write_text(''.join(json.dumps(dict(name=k,wall_seconds=v))+'\n'for k,v in totals.items()))
 boundary('4 report complete checkpoint')
 # Manifest output excludes itself, since self-hashing cannot be finite.
 manifest=GEN/'SHA256_MANIFEST982.jsonl';files=[p for p in GEN.rglob('*')if p.is_file()and p!=manifest];total=0
 with manifest.open('w')as f:
  for p in sorted(files):
   n=p.stat().st_size;total+=n;f.write(json.dumps(dict(path=str(p.relative_to(GEN)),bytes=n,sha256=sha(p)))+'\n')
 save(OUT/'GENERATED_MANIFEST982.json',dict(path=str(manifest.relative_to(ROOT)),sha256=sha(manifest),bytes=manifest.stat().st_size,files=len(files),total_bytes=total,regeneration='See report and frozen scripts; every per-call input and output retained.'))
if __name__=='__main__':
 freshness();finish()
