"""Summarize and pin this bounded synthetic practice run; launches no solver."""
import importlib.util
from pathlib import Path
spec=importlib.util.spec_from_file_location('bs1368',Path(__file__).with_name('bs1368_run.py'));c=importlib.util.module_from_spec(spec);spec.loader.exec_module(c)
R,G,ROOT=c.R,c.G,c.ROOT
def ranges(values):
 groups=[]
 for v in values:
  if groups and groups[-1][-1]+1==v:groups[-1].append(v)
  else:groups.append([v])
 return ', '.join(str(g[0]) if len(g)==1 else f'{g[0]}–{g[-1]}' for g in groups)
def main():
 c.clock('closeout_start');s=c.read(R/'STAGE1.json');d=c.read(R/'DIAGNOSIS.json');s2=c.read(R/'STAGE2.json') if (R/'STAGE2.json').exists() else None
 kids=[c.json.loads(x) for x in (R/'CHILDREN.jsonl').read_text().splitlines()];launched=[r['pid'] for r in kids if r['event']=='launch'];reaped=[r['pid'] for r in kids if r['event']=='reap'];assert sorted(launched)==sorted(reaped)
 calls=[c.json.loads(x) for x in (R/'CALLS.jsonl').read_text().splitlines()]
 for row in calls:assert row['grade']['distinct_texts']==row['distinct_texts']
 num=sum(row['grade']['accepted_texts'] for row in calls);accepted=num>0
 verdict='Short seeded restarts did not decode either pilot'
 lead=f'**{verdict}.** Readable synthetic Finnish **fi0 was recovered exactly by language order**, at its first certificate (**39.22 s**), and remained uniquely accepted through 960 s. English en0 produced no text. '
 lead+='These are L1249 29-card practice messages: supplied readers, **449/1,027 known characters**, all 27 rows and 29 names blank; the model forces row 0 to identity. No fresh-gate or Eye credit.'
 table=['|Arm|Plant|Distinct texts|Wrong-position neighbourhoods|Best correct / accuracy|True text|Accepted / decoder|','|---|---|---:|---:|---|---|---|']
 compact=[]
 for arm in ('seeded','lm','control'):
  plants=s['arms'][arm]
  for plant,g in plants.items():
   best='none' if g['best_correct']<0 else f'{g["best_correct"]}/1,027 ({100*g["best_correct"]/1027:.2f}%)'
   table.append(f'|{arm}|{plant}|{g["distinct_texts"]:,}|{g["distinct_neighborhoods"]:,}|{best}|{"yes" if g["true_text_seen"] else "no"}|{g["accepted_texts"]:,} / {g["decoder_outcome"]}|')
   compact.append(dict(arm=arm,plant=plant,**g))
 diag=[f'1. All {d["count"]:,} historical fi0 texts: {len(d["always_wrong_positions"])} positions always wrong (zero-based concatenation): {ranges(d["always_wrong_positions"])}.',f'2. Positions ever wrong: {len(d["ever_wrong_positions"])}; all lie in {min(d["ever_wrong_positions"])}–{max(d["ever_wrong_positions"])}; exact set in DIAGNOSIS.json.',f'3. Rows always different from the true key: {", ".join(map(str,d["always_wrong_rows"]))}; ever different: {", ".join(map(str,d["ever_wrong_rows"]))}.',f'4. Names different from the true key: none in any of the {d["count"]:,} witnesses.',f'5. First true-key departure in the default first-certificate path: depth {d["first_departure"]["depth"]} (root 0), forward row {d["first_departure"]["permutation"]}, cell {d["first_departure"]["cell"]}: advance-adjusted value {d["first_departure"]["chosen_value"]} instead of {d["first_departure"]["true_value"]}. No parameter is set by this open-answer diagnosis.']
 nexttask='Run an oracle ladder supplying names or rows separately on en0, en1 and fi1 to isolate the full-blank search bottleneck.'
 if s2 and s2['status']=='DEV_PASS':nexttask='Execute the frozen BLANKSEEDS fresh handoff with sealed answers and alias-checked unused works.'
 s2text='**Stage 2 and Stage 3: NOT RUN.** The declared pilot GO condition failed; this is the explicit stopping rule, not a missing implementation. No null or fresh cases were launched, and no FRESH_HANDOFF was written.'
 if s2:
  descriptions=[]
  for p in ('en1','fi1','null_en0'):
   g=s2['results'][p];best='no certified text' if g['best_correct']<0 else f'best {g["best_correct"]}/1,027' if p!='null_en0' else f'{g["distinct_texts"]:,} certified texts'
   if p=='fi1':best+=f' ({100*g["best_correct"]/1027:.2f}%), {g["distinct_texts"]:,} texts / {g["distinct_neighborhoods"]:,} neighbourhoods; true text absent'
   descriptions.append(f'{p}: {best}; {g["accepted_texts"]} accepted, decoder {g["decoder_outcome"]}')
  s2text=f'**Stage 2: {s2["status"]}; {s2["correct_plants"]}/4 correct decoder outputs.** All three calls received 960 s. '+'; '.join(descriptions)+'. '+('A frozen fresh handoff was written; no fresh cases were run.' if s2['status']=='DEV_PASS' else '**Stage 3 not triggered:** the three-of-four condition failed. No fresh handoff or fresh cases.')
 elapsed=c.clock('closeout_report');start=c.read(R/'START.json');checks=c.read(R/'GRADER_CHECK.json');t=c.read(R/'TOY.json');free=[r['free_bytes'] for r in map(c.json.loads,(R/'CLOCK.jsonl').read_text().splitlines())]
 report='\n\n'.join(['# BLANKSEEDS — step 1368, lane 3',lead,'\n'.join(table),'Seeded: eight frozen seeds ×120 s per plant. Language order: one 960 s call per plant. Control: unchanged 1367 binary/order, 960 s on en0. Historical fi0 control is 120 s, 24,574 texts, 984/1,027 best, 0 accepted; it is not an equal-time control. Decoder selection deduplicates all texts within an arm: exactly one accepted text selects, two or more abstain, zero means none. Neighbourhoods group by identical wrong-position sets. Every searched witness independently passes exact L1249 legality and all-nine physical re-encryption; per-text accuracy, suffix mean and verdict are in pinned ignored CSV files.','**Correctness:** all three seeds and language order exhaust the seven-card toy to the same **one physical text** as the unchanged/new 1367 enumerators (original 23 prefix keys, 22 invalid suffix trajectories; 102,966 independent toy candidates from the preserved 1367 oracle). Default solution order is identical. Four dev known-key round trips and four C++/unchanged-Python rule comparisons pass; each nonempty search call/arm is sampled against that same rule. The saved wrong text reproduces **−2.730923846836**, rejected against **−2.46**. Used dependencies and LM tables match 1367 pins; the protected portfolio directory was not opened, so its recorded a2b702ed6 FREEZE hash is inherited, not newly verified.','**Five-line diagnosis (historical 1367 fi0 witnesses; dev only):**\n\n'+'\n'.join(diag),s2text,'The language order scores newly fixed suffix letters with the input-only frozen table; ties prefer the cyclic shift baseline, then ascending values, when no letters become fixed. Seeded search randomizes MRV ties and each branch value. Branching, physical legality and exact text blocking otherwise stay unchanged. New arms use compact binary witness logging; the unchanged control uses its original JSONL logging. Recording overhead therefore differs and all work is charged to its own cap; no isolated ordering speed claim is made.',f'Start **{start["start_utc"]}**; report checkpoint **{elapsed:.1f}/10,800 awake seconds**. Minimum checked free disk **{min(free)/1024**3:.2f} GiB**; one numerical worker/thread; **{len(launched)}/{len(reaped)} children reaped**, including the corrected initial grader build failure. No child is left running. Stage checkpoints, source/binary pins, corrections, call summaries and regeneration protocol: `results/blankseeds_1368_20261117/`. Bulk is under ignored `generated/bs1368`, with SHA-256/size manifest. No Eye input, protected fresh plants, private fixture, other-clone writes, shared ledgers, external posting, contacts, package installs or system changes.',f'NEXT: {nexttask}'])+'\n'
 (ROOT/'notes/BLANKSEEDS_20261117.md').write_text(report)
 pending=f'''# Step 1368 — Tier 1 pending row

Short random restarts failed to decode either synthetic practice set, while language-guided search recovered the Finnish pilot exactly. {"The development pass succeeded; a sealed-answer fresh handoff is ready." if s2 and s2['status']=='DEV_PASS' else "The full development result does not pass the three-of-four rule, so no fresh handoff or Eye run is authorized."}

|Step|Hypothesis / expected observation|Test|Result|Numerical evidence|
|---|---|---|---|---|
|1368 BLANKSEEDS|Short seeded restarts escape the early wrong-choice subtree and select a >=98% legal text under the frozen rule.|Toy set equality, four round trips, eight ×120 s seeded and 960 s language runs on en0/fi0; unchanged en0 960 s control.|{"SIGNAL (synthetic dev only)" if s2 and s2['status']=='DEV_PASS' else "UNCLEAR for recovery; declared pilot STOP" if s['status']=='STOP' else "UNCLEAR; dev pass failed"}|Toy 1 identical physical text for all orders; first default departure depth 85; '''+'; '.join(f'{r["arm"]}/{r["plant"]}: '+('no text' if r['best_correct']<0 else f'best {r["best_correct"]}/1027')+f', {r["accepted_texts"]} accepted' for r in compact)+f'; Stage 2 {s2["correct_plants"] if s2 else 0}/4 correct, null {s2["results"]["null_en0"]["accepted_texts"] if s2 else "not run"} accepted. [Report](../BLANKSEEDS_20261117.md).|\n'
 (ROOT/'notes/pending/step1368_IDEAS_ROWS.md').write_text(pending)
 c.write(R/'FINAL.json',dict(status=s2['status'] if s2 else s['status'],accepted_readable_outputs=accepted,readable_fragments_seen=True,arms=s['arms'],stage2=s2,known_characters=449,total_characters=1027,eye_access=False,fresh_run=False,children_launched=len(launched),children_reaped=len(reaped),report_awake_seconds=elapsed,next_task=nexttask))
 if s2 and s2['status']!='DEV_PASS':
  assert not (R/'FRESH_HANDOFF.json').exists()
  c.checkpoint('STAGE3',status='NOT_TRIGGERED',reason='The frozen arm has fewer than three correct dev decoder outputs.',fresh_cases_generated=0,fresh_calls=0)
 import platform,sys,importlib.metadata
 c.write(R/'DELIVERY.json',dict(source_pins=[c.pin(p) for p in sorted(R.glob('bs1368_*')) if p.suffix in ('.py','.cpp')],python=sys.version,numpy=importlib.metadata.version('numpy'),platform=platform.platform(),solver_calls=len(calls),solver_allocated_seconds=sum(x['cap'] for x in calls),solver_child_seconds=sum(x['child']['seconds'] for x in calls),all_full_size_calls_capped=all(x['status']=='CAPPED' for x in calls),decoder_binary_and_grader_unchanged_since_pilot=True,driver_bookkeeping='Later additions are post-call count assertions, Stage 2 pin assertions, selection materialization, closeout helpers and optional isolated replay storage; no decoder, score, seed or cap changes.'))
 manifest=[c.pin(p) for p in sorted(G.rglob('*')) if p.is_file()];c.write(R/'BULK_MANIFEST.json',dict(files=manifest,regeneration='PROTOCOL.md',record_schema='PROTOCOL.md'))
 c.checkpoint('CLOSEOUT',status='COMPLETE',children_reaped=True,bulk_files=len(manifest),report= c.pin(ROOT/'notes/BLANKSEEDS_20261117.md'))
if __name__=='__main__':main()
