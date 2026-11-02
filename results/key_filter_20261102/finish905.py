"""Rebuild compact delivery from serialized receipts; never reads Eye input."""
from run905 import D,ROOT,G,read,write,sha,clock,pending,MACHINES
import json,statistics,subprocess

NEXT='Derive and count a text-free constraint coupling the first delayed action to its earlier reader site on fresh synthetic I_ARC/K_N1 plants, without Eye access.'
def interval(v,d=4):
 if v is None:return 'zero'
 return f'{v[0]:.{d}f}'if abs(v[1]-v[0])<1e-9 else f'[{v[0]:.{d}f}, {v[1]:.{d}f}]'
def mid(row,field='bits_removed_quantiles_bounds'):
 v=row[field];return [v[0][1],v[1][1]]
def band(row,field='bits_removed_quantiles_bounds'):
 v=row[field];return interval([v[0][0],v[1][2]])
def finish():
 clock('closeout_before');pending('close')
 controls=read(D/'CONTROLS.json');pilot=read(D/'PILOT.json');main=read(D/'MAIN.json');eye=read(D/'EYE_COUNT.json');freeze=read(D/'FREEZE.json')
 for p,h in freeze['pins'].items():assert sha(ROOT/p)==h,('frozen preservation',p)
 # Also preserve every named historical dependency, not merely the counter.
 for p,h in freeze['dependency_pins'].items():assert sha(ROOT/p)==h,('dependency preservation',p)
 for p,h in freeze['plan_pins'].items():assert sha(p)==h,('read-only synthetic plan preservation',p)
 clocks=[json.loads(s)for s in (D/'CLOCK.jsonl').read_text().splitlines()]
 last={r['stage']:r for r in clocks}
 durations={}
 for stage,start,end,cap in [('derivation','start_and_stage0_before','stage0_complete',2700),('controls','stage1_before','stage1_complete',3600),('pilot','stage2_before','stage2_complete',1800),('main','stage3_before','stage3_complete',3600),('freeze','stage4_before','stage4_freeze_complete',900)]:
  # Charge stage1's failed build rounds too, from its FIRST start.
  first=next(r for r in clocks if r['stage']==start)
  begin=0 if stage=='derivation'else first['awake_seconds']
  duration=last[end]['awake_seconds']-begin;assert duration<=cap,(stage,duration,cap)
  durations[stage]=dict(seconds=duration,cap_seconds=cap)
 write(D/'CHECKS.json',dict(passed=True,stage_durations=durations,frozen_pins_unchanged=True,historical_dependencies_unchanged=True,read_only_plans_unchanged=True,control_build_rounds=2,final_controls=controls['passed'],eye_read_count=eye['read_count'],plaintext_or_key_scoring=False,workers=1,threads=1))
 text=['# Text-free reader key filter — step905, lane1','',
 'No readable unknown text appeared. **I_ARC FILTER_WEAK; K_N1 FILTER_WEAK.** W_N1 is also FILTER_WEAK, report-only. The single frozen actual-input computation is **EYE_REPORT_ONLY** for every cell because the pilot misses the required 5% null-zero rate; every Eye prefix-filter count is nevertheless positive. No family weight, recovery-gate status or Tier2 status changes.','',
 'Start **2026-11-02T13:10:08Z**, four-hour hard end17:10:08Z. UTC elapsed is charged in full as measured awake time on this never-sleeping Mac. One single-thread worker, no subagents. [CLOCK.jsonl](../results/key_filter_20261102/CLOCK.jsonl) records every stage and main checkpoints; [CHECKS.json](../results/key_filter_20261102/CHECKS.json) charges both failed construction rounds to the controls stage.','',
 '## What is counted','',
 'The exact necessary filter requires an independent A-site bank on the83-cycle, a bijective initial face labeling, each early emitted face at an allowed shifted bank site, no adjacent doubles, and the supplied opening equalities and fork inequalities. The counted prefix has five emissions for I_ARC and four for K_N1/W_N1. All A cyclic naming origins remain possible. [FILTER.md](../results/key_filter_20261102/FILTER.md) gives the gather equations, guard proof, fifth-emission distinction, combinatorics and integer bounds.','',
 '**A surviving tuple is a survivor of this necessary prefix relaxation, not a complete action-key witness for all1,027 ciphertext characters.** Later read-site constraints involve unknown action rows/letters and are not projected out here. A zero could exclude only these committed independent-bank, +1-frame, delay3/window3 models under common-reset c1 framing; a positive establishes no full-cipher fit. This does not exclude other banks, frames, delays, guards or broader Letter-dependent families. No survivor is decoded, ranked, scored or selected.','',
 'Nominal baselines: labels log2(83!)=413.8993006704; bank53.2811926498 bits atA27 and49.7942770415 atA30; origin log2(A)=4.7548875022/4.9068905956. The integer bank totals are10,945,539,997,639,940 and976,274,579,549,360. Bank bits are the loss in the nonempty bank projection; label bits are the remaining conditional loss by chain rule. Origin bits removed are exactly0, not a rounded near-zero estimate. No action bits are counted.','',
 '## Controls and construction repairs','',
 'The final fresh round has **192/192 exhaustive seven-label comparisons**,32 per machine/toy alphabet(A2,A3), with every bank, origin and full label permutation explicitly visited. Eighteen independent literal bank histograms atN7/9/11 agree exactly with the gap formulas. All six full-size cells pass **64/64 true keys**,384 packets and394,368 characters, through committed native879 and a separate physical inverse. I_ARC additionally matches its distinct committed Python encoder.','',
 'All four faults reach the actual final-label function as FAILED_CONTROL: wrong site table, origin+1, dropped essential opening equality and swapped body. The origin fault is caught by known synthetic physical key binding; the text-free membership count is intentionally origin-invariant. The dropped-equality fault uses one essential two-body toy equation, avoiding a redundant edge in the36-pair tree. The body swap fails the frozen lengths.','',
 'A C++ closing brace, missing shell python alias/Boost headers and an optional incorrect source filename were corrected before numerical data. Control round0 then stopped because the direct K adapter omitted tape_hash; round1 passed all full-size soundness cells but stopped on an uncaught expected ValueError from the wrong-origin mutant. Both incomplete cohorts are uncredited. The final round2 regenerates every toy and full-size control with fresh seeds. No unsound count was accepted; there are no scientific tuning rounds. [CONTROLS.json](../results/key_filter_20261102/CONTROLS.json) records all checks.','',
 '## Pilot: free versus Eye framing','',
 'Sixteen public-book plants per machine/alphabet/framing, plus64 matched nulls per framing, with paired null packets across machines and alphabets. EYE uses the complete saved881 REAL equality plan and unchanged public-book759 sampler; FREE uses independent contiguous public-book windows. No raw Eye information is loaded at this stage. Square brackets are certified intervals for the median, not confidence intervals. The exact integer bounds apply per packet before quantiles are formed.','',
 '|Machine|A|Framing|Median total bits removed|Median label bits|Median bank bits|Origin bits|Null zeros/64|',
 '|---|---:|---|---:|---:|---:|---:|---:|']
 for m in MACHINES:
  for A in [27,30]:
   for framing in ['FREE','EYE']:
    c=f'{m}__{A}__{framing}';p=pilot['plants'][c];n=pilot['nulls'][c]
    text.append(f'|{m}|{A}|{framing}|{interval(mid(p))}|{interval(mid(p,"label_bits_quantiles_bounds"))}|{p["bank_bits_quantiles"][1]:.9g}|0|{n["zero"]}/64 ({100*n["zero_fraction"]:.4f}%)|')
 text+=['',
 'I_ARC has3/64=4.6875% Eye-framed pilot null zeros; K_N1/W_N1 have0/64. Thus **exclusion is not reachable by the fixed >=5% rule in any cell**, stated before stage3, and stage5 remains report-only. No threshold is lowered and no pilot sample is enlarged. FREE null rejection is63/64 for I_ARC and62/64 for K_N1/W_N1; this is not transferable to shared-opening Eye framing. [PILOT.json](../results/key_filter_20261102/PILOT.json) and [NULL_RULE.md](../results/key_filter_20261102/NULL_RULE.md).','',
 'Free-framing packets typically expose more than10 distinct early labels. Exact partition enumeration would require exponential subset state at this size, so these cells use the preregistered certified integer lower/upper counts and exact bank-existence flow. The wide upper endpoints show the limits of the cheap count. Eye-framed packets have at most8 early faces, so every main/actual count is exact. No point estimate is substituted for the free-framing intervals.','',
 '## Main:256 Eye-framed plants per cell and256 matched nulls','',
 '|Machine|A|Median total bits|5–95% total bits|Median label bits|5–95% label bits|Median bank bits (5–95%)|Null zeros/256|Label|',
 '|---|---:|---:|---|---:|---|---|---:|---|']
 for m in MACHINES:
  for A in [27,30]:
   c=f'{m}__{A}';p=main['plants'][c];n=main['nulls'][c];b=p['bank_bits_quantiles']
   text.append(f'|{m}|{A}|{interval(mid(p))}|{band(p)}|{interval(mid(p,"label_bits_quantiles_bounds"))}|{band(p,"label_bits_quantiles_bounds")}|{b[1]:.9g} ({b[0]:.9g}–{b[2]:.9g})|{n["zero"]}/256 ({100*n["zero_fraction"]:.4f}%)|{main["alphabet_labels"][c]}|')
 text+=['',
 'Origin loss is0 in every row. All plants survive; all counts are exact. Null packets are independent draws but shared across the six counter cells, so their rates are paired, not six independent replications. W_N1 shares the four-emission necessary filter with K_N1, but has separately generated valid action keys/plants. Main null rates are descriptive and cannot retroactively satisfy the failed pilot power check. [MAIN.json](../results/key_filter_20261102/MAIN.json).','',
 '## Freeze and the one actual-input count','',
 'The filter, counter, null rule, stage5 script and native counter are hashed in [FREEZE.json](../results/key_filter_20261102/FREEZE.json), committed and pushed before the actual input was read. The full framing is c0 excluded, common reset at c1, named order east1,west1,east2,west2,east3,west3,east4,west4,east5. Eye body lengths/openings/no-doubles and83-label range were already known; this is reused data with no held-out claim. The stage5 loader reads only committed data/derived/messages.json once.','',
 '|Machine|A|log2 surviving full-label tuples|Eye bits removed|Label bits|Bank bits|Origin bits|Placement versus main5–95%|Result|',
 '|---|---:|---:|---:|---:|---:|---:|---|---|']
 for r in eye['rows']:
  p=main['plants'][f'{r["machine"]}__{r["A"]}'];lo=p['bits_removed_quantiles_bounds'][0][0];hi=p['bits_removed_quantiles_bounds'][1][2];v=r['bits_removed'][0]if r['bits_removed']else None
  placement='inside'if v is not None and lo<=v<=hi else'outside'
  text.append(f'|{r["machine"]}|{r["A"]}|{interval(r["survivor_log2"],6)}|{interval(r["bits_removed"],6)}|{interval(r.get("label_bits_removed"),6)}|{r.get("bank_bits_removed")}|0|{placement}; {lo:.6f}–{hi:.6f}|{r["label"]}; positive survivors|')
 text+=['',
 f'The immutable freeze commit at actual read was `{eye["freeze_commit"]}`. Exact full and partial tuple integers are in [EYE_COUNT.json](../results/key_filter_20261102/EYE_COUNT.json). There are6 counter invocations (including optional W_N1),0 decoded characters,0 scored keys and no readable text. The positive counts are EYE_SURVIVES in the literal necessary-filter sense, with official **EYE_REPORT_ONLY** labels from failed pilot reachability. No EYE_EXCLUDES label is earned.','',
 '## Preservation, budget and closeout','',
 'Every named historical encoder/decoder/public book and read-only lane2 REAL plan is hash-checked unchanged. All new artifacts, temporary/cache files and bulk packets live in this task directory; other result directories and clones are read-only. Public normalized books were already available, so no download or install was needed. No private fixture/historical Eye answer, game/save/login, contact/external research post, unrelated process, system/power setting or event log was accessed. No recovery gate was run.','',
 'Initial filename-only discovery used rg --files results before exact allowlists were applied, exceeding the repository search-scope rule. It opened/hashed no private or historical-answer contents; later content reads were exact-path allowlisted. The raw Eye file was neither read nor hashed before stage5. The wrong optional source path returned ENOENT and was replaced by the explicitly named committed marathon52 source. An explicit py_compile syntax precheck briefly created three task-owned pyc files outside generated; they were moved into generated/cache before staging. These qualifications do not change any scientific label.','',
 'Lane1 folds every present pending IDEAS handoff, preserving labels and archiving its original bytes/hash, updates the five-sentence daily summary and requested map node, rebuilds/tests the map and checks the staged artifact budget. [GENERATED_MANIFEST.json](../results/key_filter_20261102/GENERATED_MANIFEST.json) pins bulk; [REPRODUCE.md](../results/key_filter_20261102/REPRODUCE.md) gives commands. AGENTS.md is not modified.','',
 'NEXT: '+NEXT,'']
 # Correct the nominal Finnish bank value from the exact baseline, never hand-enter it.
 bank30=__import__('math').log2(int(eye['rows'][1]['bank_total']))
 text=[s.replace('49.7942770415',f'{bank30:.10f}') for s in text]
 note=ROOT/'notes/KEY_FILTER_20261102.md';note.write_text('\n'.join(text))
 ledger=ROOT/'notes/IDEAS.md';old=ledger.read_text();marker='<!-- step905 key-filter -->'
 if marker not in old:
  summary_text='\n'.join(['## Daily summary — November 2, 2026 (UTC), step905','',
   'We counted how many initial card labelings and reader banks pass a rule that uses no guessed words.',
   'Shared openings reduced the typical information to about 13 and 12 bits for I_ARC, and 10 and 9 bits for K_N1, for the English and Finnish alphabets respectively.',
   'All 384 full-size planted controls passed after two documented construction repairs, and all four deliberately broken cases were caught.',
   'The frozen count left many possibilities on the eyes, while the pilot rejected too few matching random messages to permit an exclusion claim.',
   'No readable unknown text appeared, and the next task is to connect the first delayed shuffle to the reader position that selected it.','',marker,
   '## Step905 — Exact text-free reader key filter','',
   '|Date / Tier / ID|Hypothesis and test|Result and numbers|Scope|','|---|---|---|---|',
   '|2026-11-02 / Tier1 /905-controls|Early shifted reader membership gives a sound label/bank/origin filter.|192 exhaustive toy counts;18 exact bank histograms;384/384 full-size true keys;4/4 faults caught. Two discarded construction cohorts, fresh final seeds.|No plaintext search; [report](KEY_FILTER_20261102.md), [controls](../results/key_filter_20261102/CONTROLS.json).|',
   '|2026-11-02 / Tier1 /905-I_ARC|Count five early emissions over unknown independent bank and83! labels.|FILTER_WEAK: Eye-framed A27/A30 medians '+interval(mid(main['plants']['I_ARC__27']))+'/'+interval(mid(main['plants']['I_ARC__30']))+' bits; origin0;256 plants per alphabet.|Exact Eye-framed counts; free pilot has certified bounds. [Main](../results/key_filter_20261102/MAIN.json).|',
   '|2026-11-02 / Tier1 /905-K_N1|Count four early emissions with guard proved inactive.|FILTER_WEAK: Eye-framed A27/A30 medians '+interval(mid(main['plants']['K_N1__27']))+'/'+interval(mid(main['plants']['K_N1__30']))+' bits; W_N1 report-only same filter; origin0.|Each soundness cell64/64; no action bits or full-key witness.|',
   '|2026-11-02 / Tier1 /905-null-power|At least5% of64 Eye-framed nulls must have zero survivors.|I_ARC3/64=4.6875%; K_N1/W_N1 0/64. Exclusion unreachable; stage5 report-only.|No retrospective rescue from256 main nulls. [Pilot](../results/key_filter_20261102/PILOT.json).|',
   '|2026-11-02 / Tier1 /905-eye|One committed frozen count per machine/alphabet, no decoding or ranking.|EYE_REPORT_ONLY; all six prefix-filter counts positive;0 readable unknown text or key scoring.|Necessary relaxation only; no family-weight/Tier2/recovery-gate change. [Eye count](../results/key_filter_20261102/EYE_COUNT.json).|',
   '|905-U1 / unstarted|'+NEXT+'|UNSTARTED.|Single best next agent-only task; no follow-on started here.|',''])
  ledger.write_text(summary_text+'\n'+old)
 mp=ROOT/'data/research-map.json';data=json.loads(subprocess.check_output(['git','show','HEAD:data/research-map.json'],cwd=ROOT));node=dict(id='reader-prefix-text-free-key-filter',parent='stateful',title='Text-free early reader membership removes few key bits under Eye framing',kind='test',status='compatible',entryCondition='Committed I_ARC or K_N1/W_N1 independent bank on the83-cycle, +1 frame, delay/window3 and common c1 reset.',rule='Count bijective initial labels, independent banks and cyclic origins satisfying exact early read-site membership and supplied openings; zero only permits scoped exclusion after>=5% pilot null zeros.',observed='Step905:192 exhaustive tiny counts,18 bank histograms,384/384 soundness and4/4 faults. Eye-framed medians I_ARC12.9278/11.7046 bits; K_N1 9.6948/8.7752 bits atA27/A30. Pilot Eye null zeros3/64 and0/64, below5%; frozen Eye filter counts all positive, EYE_REPORT_ONLY.',limits='Exact necessary prefix relaxation, not a full action-key existence count. Free-framing count intervals can be wide. Origin bits removed0. No readable unknown text, scoring, cipher exclusion, family weight change or recovery-gate credit.',next=NEXT,description='Counts shifted initial face-site membership through five I_ARC or four K_N1/W_N1 emissions by exact cyclic-gap statistics and partition-lattice inclusion/exclusion; larger free-framing cases retain certified integer bounds.',evidence=[dict(path='notes/KEY_FILTER_20261102.md',label='Step905 report'),dict(path='results/key_filter_20261102/EYE_COUNT.json',label='Frozen numeric counts')])
 existing=next((n for n in data['nodes']if n['id']==node['id']),None)
 if existing:existing.update(node)
 else:data['nodes'].append(node)
 data['updated']='2026-11-02';mp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
 manifest=[]
 for p in sorted(G.rglob('*')):
  if p.is_file() and p!=G/'checkpoint.json':manifest.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
 write(D/'GENERATED_MANIFEST.json',dict(files=manifest,total_bytes=sum(x['bytes']for x in manifest),regeneration='REPRODUCE.md and literal run905.py seeds',bulk_ignored=True,excluded_mutable='generated/checkpoint.json; its successive stage records are committed in CLOCK.jsonl'))
 clock('delivery_files_complete',generated_files=len(manifest),readable_unknown_text=False)
if __name__=='__main__':finish()
