print('798_DELIVERY_ENTRY',flush=True)
from base798 import *

def run():
 clock('delivery_before',delivery=True)
 decision=read(D/'DECISION.json');assert decision['label']=='PILOT_TOO_SLOW'
 pilot=read(D/'PILOT.json');validation=read(D/'VALIDATION.json');c=read(D/'control_empty_validation.json')
 f=pilot['forecast'];empty,warm=pilot['metrics'];bounds=read(D/'HISTORICAL_DENOMINATOR_BOUNDS.json')['summary']
 controls=read(D/'final_control_replay.json');assert controls['status']=='PASS' and controls['faulty_consumers_rejected']==79
 def n(l,s,p):return bounds['groups'].get('/'.join([l,s,p]),{'n':0})['n']
 # Watch receipts are task-owned only; no process inventory or inherited handle.
 watches=[]
 for p in sorted(G.rglob('*.watch.json')):
  r=read(p);assert r['collected'] and not r['startup_stall'] and not r['cpu_error'] and not r['capped'],str(p)
  if r['status']!=0:assert 'retired_missing_import' in p.name,(str(p),r)
  watches.append(dict(path=str(p.relative_to(D)),**r))
 save('WATCH_SUMMARY.json',dict(all_collected=True,startup_stalls=0,scope='Own newly created child/group handles only',receipts=watches,current_delivery_receipt='Written and collected by parent after this process returns; excluded from self-referential manifest'))
 save('EXECUTABLE_MANIFEST.json',dict(files={p.name:sha(p) for p in sorted(D.iterdir()) if p.suffix in ['.py','.cjs','.cpp']},unchanged754=sha(ROOT/'results/key_selected_return_20261031/boot754.py')))
 save('STAGE_STATUS.json',dict(start_utc=START.isoformat(),deadline_utc=(START+datetime.timedelta(seconds=14400)).isoformat(),relocation='PASS; original seal224.053s, correction/replay still inside35-minute cap',pilot='PILOT_TOO_SLOW; final allocation frozen596.490s after start',proposal_census='NOT RUN: required complete allocation exceeds remaining time minus30-minute reserve',accepted_attribution='NOT RUN: same prospective budget gate forbids production',validation='PASS for fixed fixtures, model, stop, original pins and missing bounds; no census validation claim',production_coverage=[0,9652],attribution_coverage=[0,4096],clock=clock('delivery_status',delivery=True)))
 table=[]
 for tag,m in [('empty',empty),('warm storage',warm)]:
  node=read(G/('pilot_'+('empty' if tag=='empty' else 'warm')+'_sources.jsonl.timing.json'))
  table.append(f"|{tag}|{m['node_fixed_seconds']:.6f}|{node['cold_book_lex_seconds']:.6f}|{m['node_generation_seconds']:.6f}|{m['node_observation_seconds']:.6f}|{m['node_serialization_seconds']:.6f}|{m['python_fixed_seconds']:.6f}|{m['python_book_setup_seconds']:.6f}|{m['large_attribution_seconds']:.6f}|{m['large_validation_seconds']:.6f}|")
 denom=[]
 for law in SELECTED:
  for scope in ['all','en','fi']+['book'+str(b['book']) for b in read(D/'INPUT_ALLOWLIST.json')['books']]:
   ns=[n(law,scope,p) for p in ['all','local','illegal','companion_discard','joint']]
   denom.append('|'+ '|'.join([law,scope]+list(map(str,ns)))+'|')
 cost='\n'.join(f"|{k}|{v:.6f}|" for k,v in f['variable_seconds'].items())
 note=f'''# Joint source census with prospective throughput budget — step798, lane3

**PILOT_TOO_SLOW. No readable Eye text was sought or produced.** The corrected, prospectively frozen complete allocation is **{f['forecast_seconds']:.3f} seconds**, versus **{pilot['available_seconds']:.3f} seconds** available before the reserved30-minute delivery period. It exceeds that allowance by **{f['forecast_seconds']-pilot['available_seconds']:.3f} seconds**. The required gate forbids production, so coverage is **0/9,652 proposals (0/28,956 law/source objects)** and **0/4,096 accepted-source attributions**. No convenient subset is a census estimate. This is an honest failure of this conservative allocation to fit; it is not a measured full-census duration, cipher failure or family exclusion.

Start **2026-11-01T05:05:54Z**; hard four-hour UTC-as-awake deadline **09:05:54Z** on the supplied never-sleeping Mac. Before/after stage checks are in [CHECKPOINTS.jsonl](../results/joint_source_census_20261101/CHECKPOINTS.jsonl). The final pilot froze at05:15:50.490Z,596.490 seconds after start. Relocation originally sealed at224.053 seconds; the corrected extraction/full-fixture replay finished within the same35-minute stage cap. Pilot work, including its single retired model correction, stayed within20 minutes. Independent validation and delivery stay inside the original four-hour cap. No stage was blocked by missing implementation or public input: the explicit prospective budget rule forbids stages2/3.

## Corrected budget and actual architecture

The two796 defects are repaired in this new namespace: cold book/import/lex setup is charged once per actual process, and immutable named counts keep the **15 historical law/source objects** distinct from the **24 rows per acceptance fixture**. [ALLOCATION_MODEL.json](../results/joint_source_census_20261101/ALLOCATION_MODEL.json) version2 was frozen before two fresh timings. [ALLOCATION_PIN.json](../results/joint_source_census_20261101/ALLOCATION_PIN.json) pins its implementation. Counts are9,652 proposals×3 laws=28,956 source objects;2,048 accepted sources×2 laws=4,096; two attribution shifts;4,096 independent source validations;24 balanced main checks; four final schemas with a600-row bound and two render passes. No reused mutable collection controls an allocation count.

The tested architecture is persistent batch processing: two planned production Node starts, one for main replay and one for accepted replay, with book/lex caches across every job; nine planned Python process starts (main-job planning, accepted-job planning, main observation, attribution, independent validation, control replay, report delivery, artifact check and final metadata audit). Book indexing is charged once in each of the three phases needing it. The task-local wrappers implement those loops and caches and test them on the fixed batch. No per-source cold launch is assumed. Python and Node run serially, through unchanged754 -I -S -B and the task-local watcher; one-thread libraries, non-login pipes, marker/faulthandler, task-local temp/cache/compiler TMPDIR, single-threaded Node and cleared inherited alarms are used. Own-child interruption and wait4 collection passed before source work. No startup stalls occurred; every own child was collected, including the retired failed timing child.

All timings below are seconds. Node generation/observation/serialization columns cover the same15 historical objects. Python book setup is a one-time nine-book index, not a per-source cost. The large fixture column covers both s0 and s3 for one fixed supplied source.

|storage|Node import/book fixed|within it: book/lex|warm generation15|warm no24 observation15|Node serialization15|Python import fixed|Python book setup|large attribution pair|large independent validation pair|
|---|---|---|---|---|---|---|---|---|---|
{chr(10).join(table)}

The empty repeat took **{read(G/'timing_empty_0.watch.json')['wall_seconds']+read(G/'pilot_node_empty_0.watch.json')['wall_seconds']:.6f}s** end to end. Before the warm-storage repeat, [REPEAT_PREDICTION.json](../results/joint_source_census_20261101/REPEAT_PREDICTION.json) froze an **{pilot['repeat_prediction']:.6f}s** upper bound (first measured total×1.25 plus an explicit2s orchestration allowance); actual warm total was **{pilot['repeat_actual']:.6f}s**, so the repeat bound passes. The second storage starts populated; new consumer output goes to separate substorage. Both repeats regenerate the identical15 historical sources and independently reproduce all10 selected-law suffix plans and normalized donor coordinates. No extra historical proposal seed or outcome-selected fixture was used.

The prospectively fixed long/large fixture has two supplied degree-three donors sharing a90-column periodic passage, with clipping. It gives three components of largest164 at s0 and158 at s3. Its cost is charged conservatively to **every** accepted source, not weighted by an estimated frequency. Independent validation costs up to **{f['per_object_seconds']['validation']:.6f}s per source pair**, compared with about{max(m['historical_validation_seconds']/10 for m in [empty,warm]):.6f}s on the historical fixture average. The stress fixture is an observer/provenance control, not empirical evidence that natural781 sources have such components, and not a universal worst-case runtime theorem. This conservative fixed charge dominates the failed allocation; no post-timing weaker fixture or average-only refit is substituted.

|measured variable phase, scaled to complete fixed counts|seconds before25% margin|
|---|---|
{cost}

Variable sum **{f['variable_sum_seconds']:.6f}s**, margin1.25, plus real fixed overhead **{f['fixed_overhead_seconds']:.6f}s**, gives **{f['forecast_seconds']:.6f}s**. Node observation/serialization are distinct from Python observation/output; their two actual consumers are both charged. Cold setup is excluded from warm per-object rates. Joins, donor aggregation, JSON and rendered-table work receive the variable margin. Twelve planted count/startup mutations are rejected. [PILOT.json](../results/joint_source_census_20261101/PILOT.json) retains all phase timings, immutable counts and the frozen stop; independent arithmetic reproduces every term.

## Rehearsal, correction and control order

Exact-path discovery checked IDEAS/map for overlap; this is the authorized796 budget/census reissue.795/797 science was not consulted. Source extraction copies only the named primitives and observers; no historical main, clock, output, cipher/key/packet/detector/solver wrapper is executed. [INPUT_ALLOWLIST.json](../results/joint_source_census_20261101/INPUT_ALLOWLIST.json) and [EXTRACTION.json](../results/joint_source_census_20261101/EXTRACTION.json) bind the complete chain through796/793 and the exact781 ledgers/bulk. All source bodies, jobs and five proposal identities match796's15 fixed objects exactly. Independent Python rebuilds10 suffixes, original RNG order, passage coordinates and plans. Rejected main source hashes were never saved: deterministic reconstruction would not be historical byte authentication.

Actual extraction/regeneration/observation/proposal join/finalizer/JSON/all four rendered-table parsers and independent validation passed before any production. Missing identities remain UNKNOWN; duplicates error; local illegals, locally legal companion discards and joint passes survive the same consumers. The supplied finite acceptance controls give:

|control|local A0/A3|companion-discard A0/A3|joint A0/A3|joint/local A-rate ratio|
|---|---|---|---|---|
|companion dependent|4/8,4/8|0/4,0/4|4/4,4/4|2,2|
|independent acceptance|4/8,4/8|2/4,2/4|2/4,2/4|1,1|

The dependent companion acceptances are coupled: their conjunction is1/2, while multiplying the two1/2 marginals gives1/4 and is rejected. This is exact finite-sample consumer detection, not population power or significance. All79 prior faulty consumers are rejected again:68 identity/numeric table mutations and11 acceptance/missing/duplicate/eligibility/donor-degree mistakes. The actual serialized finalizer rehearses all six labels with first-match precedence: FAILED_CONTROL; CONTROL_ORDER_MISSED; INPUT_LIMITED/INCOMPLETE; INSTRUMENT_WEAK/PILOT_TOO_SLOW; ATTRIBUTION_COMPLETE. No required check was postponed until after production.

The23/24 and26/27 boundaries pass: s3 length26 gives no forced class; length27 gives24. Zero-offset edges are excluded, while local no24 starts strictly after the first differing clock. The supplied same-book-coordinate control makes **32 size-six literal classes** from two degree-three donors while the forced graph's largest class is3. Periodicity, other-literal joins, context-admitted donor edges, clipping and last writes are kept separate. Degree<=5 bounds only the forced graph. Fixed-order cumulative R/J/M differences are bookkeeping, not unique causal allocations; mixed categories remain visible.

The exact residual involution has two enumerated states, eight disjoint within-body transpositions, no-move probability1/2, T(T(x))=x, and preserves donor blocks, openings, lengths and each body's residual histogram. Its planted residual effect changes present→absent. No full-packet uniformity or mixing is claimed.

One initial timing attempt stopped on a missing import before emitting a budget result. Its collected failure and partial storage are retained. The arithmetic audit then identified one value-changing pilot fault: join/aggregation/render cost was misclassified outside the25% margin. The single allowed correction retired version1 in generated/retired_budget_v1, moved all those costs under the margin and explicitly added large-graph JSON serialization. A fresh complete control replay and extraction preceded version2 and both fresh timings. No source/RNG/count/threshold changed, and no second model correction/refit occurred. [REPAIRS.json](../results/joint_source_census_20261101/REPAIRS.json) records both events. The correction does not turn the final too-slow allocation into a pass.

## Production coverage, bounds and absent attributions

A0/A3 remain exactly793's: s0/s3, M>=12, largest<=5,327<=R+shiftR<=399,100<=J+shiftJ<=122, shifts(20,5)/(22,7). Literal matches need original24+s characters before trimming s. Every zero offset is excluded from the shifted graph. R counts positions in nontrivial classes, J counts classes, and M counts strict-positive-overlap merged pair/offset intervals; M is not R−J. There is no arbitrary source-failure cutoff or independence assumption.

The following are **original ledger denominators only**, checked by identity reconstruction and original pins. They are not new source observations. For every listed population, both A0 and A3 have deterministic bounds **[0,n]**, with0 known source observations, n UNKNOWN, and all real rate ratios NA. No full-source observation, bad-law witness replay or attribution beyond fixed fixtures is credited.

|law|stratum|all proposals|locally legal|local illegals|legal companion discards|joint retained|
|---|---|---|---|---|---|---|
{chr(10).join(denom)}

The historical all-proposal patterns, in BASELINE/circulation/record order, are **{canon(validation['historical_acceptance_patterns'])}**. These are saved flags only; new observation patterns are UNKNOWN. The anchors remain circulation7,985 local/4,913 companion rejects; record7,026/3,954; joint3,072 of9,652. Complete per-book/language missing bounds and exact partitions are in [HISTORICAL_DENOMINATOR_BOUNDS.json](../results/joint_source_census_20261101/HISTORICAL_DENOMINATOR_BOUNDS.json) and [MISSING_BOUNDS_TABLE.md](../results/joint_source_census_20261101/MISSING_BOUNDS_TABLE.md); zeros in A lower-bound columns are not observed zero counts.

Real companion-bias direction/magnitude, local/joint A numerators, above-five class counts, mixed-category donor attribution, R/J/M changes and any unresolved real witnesses all remain **UNKNOWN**. Accepted-source coverage is0/2,048 for circulation and0/2,048 for record fields. The provided provenance machinery and finite controls establish why donor degree alone is insufficient; they do not establish how often shared book coordinates, periodicity, context or other literal joins matter in the accepted census. There is no supported empirical source premise from this unrun census and no new source promotion.

## Independent validation, preservation and limits

[VALIDATION.json](../results/joint_source_census_20261101/VALIDATION.json) independently rebuilds all allocation terms, the original9,652 trial identities, denominator partitions and all eight historical flag patterns in empty storage. It rechecks30 repeated historical objects (15 distinct),20 suffix reconstructions (10 distinct), four large-fixture graphs, all original input pins and absence of production files/FREEZE. Final control replay rebuilds24 tables and all79 faulty consumers in separate empty storage. Missing bounds/tables are rebuilt using both aggregators. [PRESERVATION.json](../results/joint_source_census_20261101/PRESERVATION.json) confirms every allowlisted historical byte unchanged. These are fixture/stop validations, not a late census or restored historical credit.

781 FAILED_CONTROL,793 CONTROL_ORDER_MISSED and796 FAILED_CONTROL remain unchanged. No raw Eye read/hash/reconstruction, private fixture/historical answer, game, save, login, new download/install, contact, external research post, other-process intervention or system/power setting change occurred. All writes/temp/cache are task-local. Shared ledgers, README, AGENTS, maps and other pending files are untouched. All own workers finish and are collected before delivery; no process inventory/lookup was used. **Family/card/key-bit/recovery-gate credit is zero.** Reproduction commands and ignored bulk hashes: [REPRODUCE.md](../results/joint_source_census_20261101/REPRODUCE.md), [GENERATED_MANIFEST.json](../results/joint_source_census_20261101/GENERATED_MANIFEST.json).

## Ranked unbuilt ideas

This substantive reissue again fails its prospective budget. Recommend a different question, not a third unchanged census attempt. These ideas are unbuilt and none was started; scores are60×subjective plausibility/estimated minutes, not evidence weights.

1. Characterize when literal context admits a donor edge that the donor-only24+s rule rejects; prove a minimal small-instance theorem or counterexample with exact interval certificates.15min,0.85,score3.40.
2. Derive an interval-incidence bound for unions of degree-limited donor blocks with shared normalized-book coordinates, retaining distinct clocks and clipping.25min,0.70,score1.68.
3. Enumerate an entire larger tiny residual-swap component with openings, donor blocks and per-body histograms fixed; distinguish component uniformity from full-packet mixing.30min,0.70,score1.40.
4. Classify the minimal mixed edge-category patterns needed to join more than five forced components, using supplied finite constructions rather than new natural-source draws.30min,0.65,score1.30.
5. Prove which R/J/M differences are invariant under category ordering and which are only cumulative bookkeeping, on an exhaustive tiny interval-graph catalogue.35min,0.60,score1.03.
6. Design an output-sensitive interval certificate validator with a proved operation bound, then benchmark only supplied geometry; do not automatically authorize another census.45min,0.60,score0.80.

NEXT: Characterize context-admitted donor edges with an exact small-instance theorem/counterexample audit, without another census.
'''
 (ROOT/'notes/JOINT_SOURCE_CENSUS_20261101.md').write_text(note)
 pending=f'''# Step798 lane3 pending handoff

The source-only replay chain and prospective budget were repaired, frozen and independently checked on exactly 15 historical objects; all 79 faulty consumers and 12 budget mutations are rejected. The complete allocation is {f['forecast_seconds']:.3f}s versus {pilot['available_seconds']:.3f}s available, so PILOT_TOO_SLOW preserves 0/9652 proposal and 0/4096 attribution coverage; all real A/bias/above-five measurements remain UNKNOWN and family/key/gate credit is zero.

|Tier|Idea/question|Fixed scope|Result and qualification|Reference|
|---|---|---|---|---|
|1|798 prospective joint-source census allocation|Original9652 proposals×3 laws and4096 accepted selected-law sources; immutable15 historical fixtures, real cold starts,25% variable margin|PILOT_TOO_SLOW:{f['forecast_seconds']:.3f}s forecast>{pilot['available_seconds']:.3f}s available; no production, sample change or average-only refit. Historical781/793/796 labels unchanged.|[Report](../JOINT_SOURCE_CENSUS_20261101.md)|
|1|798 companion and donor consumer rehearsal|Same finite8-proposal acceptance controls,32 size-six literal classes from degree-three donors, exact residual involution|Controls pass before production; dependent local A4/8→joint4/4, independent2/4;79 faulty consumers+12 budget mutations rejected. Supplied controls only, no source-frequency/mixing claim.|[Validation](../../results/joint_source_census_20261101/VALIDATION.json)|

NEXT: Characterize context-admitted donor edges with an exact small-instance theorem/counterexample audit, without another census.
'''
 (ROOT/'notes/pending/step798_IDEAS_ROWS.md').write_text(pending)
 files=[]
 for p in sorted(G.rglob('*')):
  if not p.is_file() or any(x in p.relative_to(G).parts for x in ['tmp','cache']) or p.name=='watch798' or p.name.startswith('delivery_'):continue
  files.append(dict(path=str(p.relative_to(D)),bytes=p.stat().st_size,sha256=sha(p)))
 save('GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(v['bytes'] for v in files),scope='Task-owned ignored fixtures, source replay, populated/empty timings, retired model/failed import, final empty rebuild and collected logs; tmp/cache/native binary/current delivery logs excluded'))
 clock('delivery_after',delivery=True)
 print(canon(dict(label=decision['label'],forecast=f['forecast_seconds'],available=pilot['available_seconds'],watch_receipts=len(watches),generated_bytes=sum(v['bytes'] for v in files))),flush=True)

if __name__=='__main__':run()
