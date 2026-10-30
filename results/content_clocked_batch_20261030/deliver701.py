"""Build compact receipts, owner report and lane1 handoff from sealed rows."""
from analysis701 import *

def pctci(v):return f"{v['count']}/{v['n']} [{100*v['exact95'][0]:.3f}%, {100*v['exact95'][1]:.3f}%]"

def main():
 clock('delivery_report_before',delivery=True);checkseal('NUMERICAL_SEAL.json');assert load(D/'VALIDATION.json')['status']=='PASS'
 z={s:load(D/('MAIN_SUMMARY_'+s.upper()+'.json')) for s in ('all','en','fi')};v=load(D/'VERDICT.json');val=load(D/'VALIDATION.json');sel=load(D/'SELECTION.json');pw=load(D/'POWER.json');co=load(D/'COVARIANCE.json');locks=load(D/'LOCK_CHECK.json');toy=load(D/'TOY_ONSET.json');aa=load(D/'MAIN_A.json');forecast=load(D/'RUNTIME_FORECAST.json')
 contexts=['notes/MARATHON33_MASK_AND_CONCENTRATION_20261030.md','notes/MARATHON34_RETURN_DELAY_WITHOUT_PASSAGE_DELAY_20261030.md','results/marathon34_20261030/THEORY.md','results/marathon34_20261030/MENU.json','notes/DICE_PARITY_LOCK_20261030.md','notes/REPEAT_MAP_DELAY_TENSION_20261030.md','notes/SINGLE_REGISTER_COMMUTATION_20261030.md']
 save('CONTEXT_PINS.json',dict(files=[pin(ROOT/p) for p in contexts],unreviewed_inputs=[662,685],forbidden_step_contents_read=0))
 # Every post-fork run is in saved rows and the replay index. Openings are
 # deterministic and excluded from the binding statistic, with six per group.
 save('OPENING_RUNS.json',dict(definition='Opening equal runs, separate from post-fork run13. Same for originals and nulls by the fixed opening-tree invariant.',pairs=[dict(pair=p,position=0,length=ell,kind='opening') for p,ell in [([0,1],24),([0,2],24),([1,2],24),([6,7],20),([6,8],20),([7,8],20)]],main_counts={a:6*x['n'] for a,x in z['all'].items()},postfork_index=val['run_index']))
 # Remove only whitespace when a large compact receipt approaches blob limits.
 compact=[]
 for p in sorted(D.glob('*SUMMARY_*.json')):
  obj=load(p);p.write_text(json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n');assert load(p)==obj;compact.append(p.name)
 save('JSON_COMPACTION.json',dict(status='PASS',formatting_only=True,values_unchanged=True,files=compact,formatting_repair_number=2,reason='Compact identical JSON values so detailed run receipts meet the per-blob artifact budget.'))
 table=['|Arm|n|Exact mask, exact95|Post-fork run13 groups, exact95|Joints, exact95|Corners, exact95|E, exact95|Median J, exact95|','|---|---:|---|---|---|---|---|---|']
 for a in ORDER:
  if a not in z['all']:continue
  x=z['all'][a];table.append('|'+ '|'.join(map(str,[a,x['n'],pctci(x['exact_mask']),pctci(x['run13']),pctci(x['joint']),pctci(x['group_corner']),pctci(x['E']),str(x['features']['J']['overall']['median'])+' '+str(x['median_J_exact95'])]))+'|')
 native=['|Arm|EN reachable s / B|FI reachable s / B|N83 onset|','|---|---|---|---|']
 for a in ARMS:
  rr=[r for r in co['native'] if r['id']==a];native.append(f"|{a}|{rr[0]['reachable_memories']['maximum_s']} / 27|{rr[1]['reachable_memories']['maximum_s']} / 30|1|")
 lang=['|Language|Arm|Exact / shape|13-run groups|Joints / corners / E|Median J, exact95|','|---|---|---|---:|---|---|']
 for s in ('en','fi'):
  for a in ('K0',*sel['kept'],'R_6_3'):
   x=z[s][a];lang.append('|'+ '|'.join(map(str,[s,a,str(x['exact_mask']['count'])+' / '+str(x['shape_mask']['count']),x['run13']['count'],' / '.join(str(x[f]['count']) for f in ('joint','group_corner','E')),str(x['features']['J']['overall']['median'])+' '+str(x['median_J_exact95'])]))+'|')
 (D/'RESULTS_TABLE.md').write_text('\n'.join(table)+'\n\n'+'\n'.join(lang)+'\n')
 zero_bound=cp(0,load(D/'ALLOCATION.json')['n'])[1]
 collisions=load(D/'COLLISION_CENSUS.json')['rows'];covwords=sum(r['toy_words'] for r in co['toys']);covchars=sum(r['characters'] for r in co['toys']);covcases=sum(r['cross_phase_cases'] for r in co['toys'])
 end=dt.datetime.now(dt.timezone.utc).isoformat()
 report=f'''# Content-clocked batches — step701, lane2

**{v['status']}. No readable unknown text appeared or was sought.** Four non-deck, bank-free machines pass the corrected prime-size lock, decoding, no-double and covariance gates. The two selected coarse aggregates complete the full main cohort. No exact mask occurs in either retained arm; their source-only compatible-window totals A are also zero. Long return runs occur often, but this does not establish the required two-fork natural plaintext form. The full-candidate power gate is descriptive-only, and all weights remain unchanged.

Start UTC **{START.isoformat()}**; four-hour measured-awake cap14,400s and delivery reserve1,200s. UTC elapsed is charged conservatively as awake on the nonsleeping Mac. Report build is **{end}**. Stage1 freezes12:22:30UTC, the corrected Stage2 final checkpoint is12:32:24UTC, and Stage3 allocation freezes12:38:24UTC. [CLOCK](../results/content_clocked_batch_20261030/CLOCK.jsonl) retains every before/checkpoint time. One serial numerical worker/thread, absolute `/Users/vycdev/eyeloop/venv/bin/python`, inherited nice10, no subagents, no other-process or system/power-setting action. No helper remains after delivery.

## Exact class, cost and prior scope

[THEORY](../results/content_clocked_batch_20261030/THEORY.md), [ARMS](../results/content_clocked_batch_20261030/ARMS.json) and [PROTOCOL](../results/content_clocked_batch_20261030/PROTOCOL.json) precede statistics. Emit L[(q+h+a) mod83], retain previous plaintext h and pending sum z. Advance q by A each letter and add the completed frame's residue only on a content trigger. UP closes on a>=h; DOWN on a<=h. Fine m24 and coarse m2 give the four ranked arms UP_SUM24, DOWN_SUM24, UP_SUM2, DOWN_SUM2. The only secret freedom is static label naming: log2(83!)=413.899301 formal bits, at most32 bits in the inherited seed prior; public mechanics0 and deduced bits0.

The adjacent-address difference is A+g+b-h in1..82, proving no doubles with no guard or banks. In a common passage, the first shared comparison trigger clears both pending sums. A strictly descending/increasing chain cannot avoid a reset for A inputs, so B=A unconditionally, including cross-phase and unequal-prefix starts. Thereafter a fixed conjugate cyclic translation holds on every later letter and continuation. This also predicts commuting **guaranteed** maps before any statistic; partial incidental detected maps need not commute. There is no fixed output bank, parity, block or letter-class projection at prime83: constant0 advances by A and reaches every label. Prime-degree transitivity rules out preserved nontrivial blocks. Composite N8/N9 blocks are retained as report-only observations.

For iid letter probabilities p, absence of the UP synchronization certificate has exact probability e_L(p0,...,p[A-2]); DOWN excludes p0 instead. Under uniform letters it is choose(A-1,L)/A^L for L<A and zero thereafter. This is an upper bound on actual failure, not a rate assertion for the correlated pinned source. At L25 the uniform certificate-failure bounds are {math.comb(26,25)/27**25:.8g} EN and {math.comb(29,25)/30**25:.8g} FI. The measured native bounds are:

{chr(10).join(native)}

Two forks rejoin literally when their closed-frame residue totals agree modulo83 and their remaining memories agree. For one jointly framed aggregate with probabilities p_g, the collision rate is sum p_g²>=1/D. Restricting all four output fork positions to inequality must be counted separately. The exact uniform-descending-triple census gives coarse/fine restricted fork probabilities **{collisions[0]['conditional_restricted_fork']:.6f}/{collisions[1]['conditional_restricted_fork']:.6f} EN** and **{collisions[2]['conditional_restricted_fork']:.6f}/{collisions[3]['conditional_restricted_fork']:.6f} FI**, conditional on the stated shared boundaries. These are artificial explanatory laws, not TB3 rates. Coarse collisions add entire common suffixes to returns, explaining an expected upward S2 pressure; accidental equalities prevent a monotonic theorem. [COLLISION_CENSUS](../results/content_clocked_batch_20261030/COLLISION_CENSUS.json) gives exact numerators, denominators and aggregate diversity2 versus24.

The unmodified-key witness is shared9^24, forks [8,4,0,9]/[7,3,2,9], shared9^4, the same fork, then shared9^13. Both triples sum12 and both four-letter frames sum21. DOWN reflects every input. All eight EN/FI witnesses physically produce24=,4!=,4=,4!=,13=. The mechanism choice is **post hoc for this mask**. It requires aggregate-equal forks with the stated shared middle and tail; no such plaintext form is guessed for the Eyes.

496's cross-input update-collision escape applies: different inputs can emit different labels yet choose a common successor. 685's fixed-reader immediate-right-action support theorem does not directly apply to this content-memory machine. CONTENT_CLEAT is a nearest content-trigger prior, but it selects an immediate deck action rather than closing an aggregate frame. The excluded EDGE_SUM/FOLD arms are not run: those emit L[q+a] and add a+h+1 every tick; this class emits L[q+h+a] and commits a content-frame residue. No R_k_d rail, S3, DICE24, DP24, PORTAL, LATIN or EDGE candidate is run; DICE24 and the four650 arms are positive lock controls only. 662 and685 are explicitly unreviewed inputs, not settled facts.

## Controls, source counter and repair

The copied661 detector/E reducer/corner, unchanged632 TB3/A+BE3 source, nine books, K0 and protected-block null are authenticated through [INPUTS](../results/content_clocked_batch_20261030/INPUTS.json). Allowed context is pinned separately. No source-law change, rejection/resampling by A, fitted unknown key, Eye raw read or hash occurs. The sole Eye representation is T=(363,111,252), its published receipt and the supplied constants. No private fixture or historical answer, game/save/login, network fetch/install, contact/external research post, other-process intervention, settings or power/event logs. All writes stay under the owned repository paths. An initial filename-only inventory was broader than exact-path discipline; no forbidden step content was opened, and subsequent content access is allowlisted.

The copied685 checker exhausts all nontrivial partitions at primeN7/N11, with N83 proved independently; N8/N9 are report-only. DICE24 and all four650 batch controls fire, and guarded K0 stays silent. Every arm survives; refill is not invoked. Two independent encoders/decoders cover **{covwords:,} toy word/state instances /{covchars:,} characters**. There are **{covcases:,} cross-phase common-word cases and0 post-B violations**, plus exact finite-state settling censuses. Native adjacency inequalities and every constructive witness pass. [LOCK_CHECK](../results/content_clocked_batch_20261030/LOCK_CHECK.json), [COVARIANCE](../results/content_clocked_batch_20261030/COVARIANCE.json), [TOY_ONSET](../results/content_clocked_batch_20261030/TOY_ONSET.json) preserve the finite scopes; toy minimum onsets are infinity except DOWN_SUM2's1 at both primes, not extrapolated from N83.

One logic repair is spent **before the pilot**: the source-only A counter originally demanded full state equality before the first common input, omitting a rejoin completed by that input. It now counts every shared-plaintext fork geometry with the exact symbolic address mask; complete closure is an extra flag. The original bytes and physical outputs are preserved under ignored generated/pre_repair, and every control reruns on the same physical seeds. Pilot exceptions/selection count run events; uncertainty and sign tests use whole-group indicators. No second logic fault occurs. One formatting repair canonicalizes passage dictionary display; a second removes JSON whitespace with identical values. [REPAIR](../results/content_clocked_batch_20261030/REPAIR.json), [FORMATTING](../results/content_clocked_batch_20261030/FORMATTING.json), [JSON_COMPACTION](../results/content_clocked_batch_20261030/JSON_COMPACTION.json).

The real finalizer and Markdown renderer pass52 serialized actual-arm verdict cases, exact count-tail and nearest-rank boundary oracles, plus the full3^8 paired-median boundary grid. A one-bit mask-reducer fault is caught. The full-size physical control uses both detectors and independently re-encrypts/decodes every original and verifies its own null. Source-only A is sealed **before** any arm groups in each cohort. Because static naming cannot alter equalities, A is the conditional expected number of compatible windows over the naming key, computed from the complete plaintext frame trace. Primary A is the E1/W1 opening window; any-window A scans all aligned pairs. These are counts in sampled sources, not an assertion that the source population has rate zero.

## Pilot, planning and full main

Pilot:256 paired blocks per arm,128EN/128FI balanced by book;64 own/K0 nulls; R_6_3 exposed on256. K0 has113 joints. No arm hits a kill. Fine UP/DOWN have paired median J losses13.5/19 and7/8 run-bearing groups, so both continue as MAP_LOSS_EXPOSED but rank below coarse arms. Coarse UP/DOWN have115/107 run-bearing groups and paired median losses8/9; no exact masks or A windows occur. The binding K0/null noncommutation sign-flip p is4.336808689942018e-19. Its observed sum is **-40,945** (K0 lower than null); the frozen gate requires discrimination p<=.05, not a positive direction. [PILOT_KILLS](../results/content_clocked_batch_20261030/PILOT_KILLS.json) is written before selection/power. [Pilot tables](../results/content_clocked_batch_20261030/PILOT_TABLES.md), [mask table](../results/content_clocked_batch_20261030/PILOT_MASKS.md).

The exact-mask planning point .003 versus K0/null .0002 is simulated through the actual finalizer, with identically paired at-K0 joint/corner/J values. Full-candidate powers are **.075 and.090**, with Monte Carlo exact intervals in [POWER](../results/content_clocked_batch_20261030/POWER.json). Candidate-or-partial powers are.860/.879. We conservatively require full MASK_CANDIDATE for the power gate; this interpretation is explicit before simulation, and produces DESCRIPTIVE_ONLY. The planning alternative presupposes compatible source forks and does not erase the observed pilot A=0. Count, exact-tail, joint5-point and even-median boundaries are checked first; no inherited685 power surrogate is used. The doubled component forecast is **{forecast['forecast']['total_doubled']:.3f}s**, fits, and requires no pruning.

Main: **4,096 fresh paired blocks per retained arm and K0**, half EN/FI; **1,024 own/K0 protected nulls** and **1,024 R_6_3 report-only references**. Whole groups are the uncertainty unit, with exact Clopper–Pearson intervals and exact one-sided paired sign tests. These are conditional arithmetic summaries under the pinned books/key/source prior, not iid claims about all prose. A zero count is an upper bound: for0/4096 the two-sided95% upper rate bound is **{100*zero_bound:.5f}%**. R_6_3/null rows use their smaller paired subsets; no denominator is silently scaled to4096.

{chr(10).join(table)}

{chr(10).join(lang)}

The authoritative first-match verdict is **{v['status']}**, overall and by language as saved in [VERDICT](../results/content_clocked_batch_20261030/VERDICT.json). A summed over the main is0 for both arms, both languages, and the any-window scan. The constructive mask holds, but this sampled source supplies no compatible two-fork windows. Mask events per expected window are undefined0/0. This does not refute the machine class or prove population absence. The numerous single 13-runs are a different and much less restrictive event. There is no positive weight change, cipher SIGNAL, family exclusion, Tier2 promotion or recovery-gate credit.

[MAIN_TABLES](../results/content_clocked_batch_20261030/MAIN_TABLES.md), [MAIN_MASKS](../results/content_clocked_batch_20261030/MAIN_MASKS.md), [MAIN_EXTENDED](../results/content_clocked_batch_20261030/MAIN_EXTENDED.md) and the compact summary JSON give all five floors and binding floor, all occupancy bins, S2/E8, E, H, flatness all/b/bc, R/J/M quantiles overall/within corners, shape masks and run positions. [OPENING_RUNS](../results/content_clocked_batch_20261030/OPENING_RUNS.json) separates the six deterministic opening runs per group; every `run_events` record is post-fork. Exact integer tail receipts retain logarithmic p values when a floating display underflows; float0 is not an exact zero probability.

## Independent validation and delivery

Every original in physical/pilot/main independently re-encrypts and decodes: **{val['all_original_groups']:,} groups /{val['independent_physical_characters']:,} characters**, covering every E and exact-mask/run group and well over512 other groups. All **{val['protected_null_groups']:,}** nulls pass independent opening, histogram, protected-block permutation and no-double checks; they are randomized controls, not claimed parent-key legal encryptions, and their2048-proposal sampler has no mixing proof. Slow detector, five floors, lag counts, masks/runs and BFS R/J/M agree on16 distinct8EN/8FI blocks, **{val['slow_packets']} packets**. IDs: `{val['slow_distinct_balanced_blocks']}`. Eight whole paired blocks regenerate from seeds; all4096 source covariates also regenerate. Every numerical/finalizer table canonically rebuilds in empty storage with the real Markdown renderer, with all scientific seals unchanged. [VALIDATION](../results/content_clocked_batch_20261030/VALIDATION.json), [EXACT_PAIRED_TESTS](../results/content_clocked_batch_20261030/EXACT_PAIRED_TESTS.json), [REPRODUCE](../results/content_clocked_batch_20261030/REPRODUCE.md).

Shared IDEAS/README/AGENTS/research maps and other pending files are untouched. Only [step701 pending rows](pending/step701_IDEAS_ROWS.md) are supplied to lane1. The98%-plus-proven-equivalence recovery gate remains unchanged and untested.

NEXT: Prove whether the frozen TB3/A+BE3 source can generate the required two-fork plaintext geometry, without changing its law.
'''
 (ROOT/'notes/CONTENT_CLOCKED_BATCH_20261030.md').write_text(report)
 pending='''Content-clocked non-deck batches synchronize without alternating banks and can physically realize the exact mask, but no compatible source window or exact mask appeared in the full cohort. Coarse aggregates produce frequent13-runs while raising S2; SOURCE_LIMITED and the conservative full-candidate power gate give no weight update.

|Tier|Step|Arm / claim|Result|Evidence|
|---|---|---|---|---|
'''
 for a in ARMS:
  if a in z['all']:
   x=z['all'][a];result=f"SOURCE_LIMITED; n{x['n']}; exact{x['exact_mask']['count']}; run13 groups{x['run13']['count']}; joints{x['joint']['count']}; corners{x['group_corner']['count']}; E{x['E']['count']}; Jmedian{x['features']['J']['overall']['median']}; no doubles"
  else:result='Pilot exposed only; eligible, MAP_LOSS_EXPOSED; not retained by frozen rank; no main estimate'
  pending+=f"|1|701|{a}|{result}|[report](../CONTENT_CLOCKED_BATCH_20261030.md)|\n"
 pending+='|1|701|Bounded content clock / source opportunities|B27/30 unconditional; all4 prime lock/codec/covariance controls pass; no exact mask/A windows; no class exclusion, SIGNAL or recovery credit|[theory](../../results/content_clocked_batch_20261030/THEORY.md)|\n'
 (ROOT/'notes/pending/step701_IDEAS_ROWS.md').write_text(pending)
 clock('delivery_report_checkpoint',delivery=True)

if __name__=='__main__':main()
