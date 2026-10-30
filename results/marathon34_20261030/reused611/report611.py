"""Deterministic delivery artifacts from sealed saved rows; no new experiment."""
from common599 import *
import study599 as T
import statistics,collections

def card(z):
 lines=['|Arm|Five floor hits P/X/C/NC/T; binding|Five/six joints; corner exact95%|S2 / E8|Five occupancy bins|Rise group / pooled; first-event H|Flatness all / b / bc|Class F fraction all / b / bc; class chi² all / b / bc|Offsets; 13-run / E1W1-13; masks|','|---|---|---|---|---|---|---|---|---|']
 for c in T.ROW_ORDER:
  if c not in z:continue
  v=z[c];fmt=T.S.fmt
  lines.append('|'+c+'|'+'/'.join(str(v['floor_hits'][f]) for f in T.FLOORS)+'; '+','.join(v['binding_floors'])+'|'+f"{v['joint_count']}/{v['n']}; {v['six_joint_count']}/{v['n']}; {v['corner_count']}/{v['n']} "+str(v['corner_exact95'])+'|'+fmt(v['S2'])+' / '+fmt(v['E8'])+'|'+' / '.join(fmt(v['occupancy_'+s]) for s in T.BINS)+'|'+fmt(v['rise_ratio'])+' / '+fmt(v['pooled_rise_ratio'])+'; '+fmt(v['first_event_H'])+'|'+' / '.join(fmt(v[x]) for x in ('flatness','b','bc'))+'|'+' / '.join(fmt(v['class_F_fraction_'+m]) for m in ('all','b','bc'))+'; '+' / '.join(fmt(v['class_chisq_'+m]) for m in ('all','b','bc'))+'|'+str(v['offset_distribution'])+f"; {v['run13_count']}/{v['n']} / {v['E1W1_run13_count']}/{v['n']}; {v['E1W1_distinct_masks']}"+'|')
 return '\n'.join(lines)+'\n'

def main():
 clock('delivery_reports_before',True);z=json.loads((D/'MAIN_SUMMARY.json').read_text());langs=json.loads((D/'MAIN_LANGUAGES.json').read_text());gate=json.loads((D/'PILOT_GATE.json').read_text());verdict=json.loads((D/'VERDICT.json').read_text());guard=json.loads((D/'GUARD_VERDICT.json').read_text());replay=json.loads((D/'REPLAY.json').read_text())
 for file,content in [('MAIN_FULL_CARD.md',card(z)),('MAIN_LANGUAGE_FULL_CARDS.md','\n'.join('## '+l+'\n\n'+card(langs[l]) for l in ('en','fi')))]:
  (D/file).write_text(content);assert content==(''.join([card(json.loads(json.dumps(z,sort_keys=True)))]) if file=='MAIN_FULL_CARD.md' else '\n'.join('## '+l+'\n\n'+card(json.loads(json.dumps(langs[l],sort_keys=True))) for l in ('en','fi')))
 # Empty rebuild of full cards too: saved rows, fixed arm list, no dictionary-order dependency.
 for file in ('MAIN_FULL_CARD.md','MAIN_LANGUAGE_FULL_CARDS.md'):
  p=D/file;expected=p.read_bytes();p.unlink();content=card(z) if file=='MAIN_FULL_CARD.md' else '\n'.join('## '+l+'\n\n'+card(langs[l]) for l in ('en','fi'));p.write_text(content);assert p.read_bytes()==expected
 n=gate['main_size']['n'];best=verdict['best_cell'];b=z[best] if best else None
 # Detailed paired losses for every encoder/reference and language, using the whole group as unit.
 rows=T.rows(G/'main/scores.jsonl');by={(r['id'],r['trial']):r for r in rows};ts=sorted(r['trial'] for r in rows if r['id']=='K0');loss={}
 for i,c in enumerate(T.ROW_ORDER):
  if c not in z:continue
  loss[c]={}
  for j,l in enumerate(('all','en','fi')):
   use=[t for t in ts if l=='all' or by['K0',t]['language']==l]
   loss[c][l]=T.paired_estimate([by['K0',t]['passages']-by[c,t]['passages'] for t in use],611840000+100*i+j)
 save('PASSAGE_LOSS.json',loss)
 books={c:{l:dict(collections.Counter(str(by[c,t]['book']['id']) for t in ts if by[c,t]['language']==l)) for l in ('en','fi')} for c in z}
 for c in books:
  for l in books[c]:assert max(books[c][l].values())-min(books[c][l].values())<=1
 save('BALANCE.json',dict(status='PASS',groups=n,language_each=n//2,book_counts=books))
 compare=[x for x in [best,'K0',best+'_NULL' if best else None,'LF4_TC6','QT_TC6_3',T.NG] if x]
 comp=T.table({c:z[c] for c in compare})
 g=guard['readings']['triangle_hit'];gj=guard['readings']['joint'];effect=g['effect_NG_minus_QT'];d=guard['doubles'];fmt=T.S.fmt
 contrasts=json.loads((D/'STRUCTURAL_CONTRASTS.json').read_text())['contrasts'];contrast_lines=['|Arm minus QT|Triangle hits|Five-floor joints|S2|Occupancy1–4|','|---|---|---|---|---|']
 for c in T.CELLS:
  if c not in contrasts:continue
  def textf(k):
   q=contrasts[c][k];return fmt(q['mean_difference'])+' '+str(q['bootstrap95'])
  contrast_lines.append('|'+c+'|'+'|'.join(textf(k) for k in ('triangle_hit','joint','S2','occupancy_1_4'))+'|')
 floor_text='/'.join(str(b['floor_hits'][f]) for f in T.FLOORS) if b else 'not applicable'
 note=f'''# Marathon32 rerun and direct guard contrast — step611

**{verdict['verdict']}; guard verdict {guard['verdict']}. No readable unknown text appeared or was sought.** This authorized rerun fixes the serialized table order and completes the previously stopped frozen experiment. The main uses **{n} fresh whole groups per retained arm, {n//2} English and {n//2} Finnish**, balanced across the same nine pinned public books. Kept arms: **{', '.join(gate['selection']['kept'])}**. Best arm by the frozen ordering is **{best}**, with five-floor hit counts **{floor_text}**, **{b['joint_count']}/{n} five-floor joints**, **{b['six_joint_count']}/{n} six-floor joints**, and **{b['corner_count']}/{n} corners**, exact95% **{b['corner_exact95']}**. Binding: {', '.join(b['binding_floors'])}. Weights: **{verdict['weights']}**.

## Scope, authentication and timing

Owner/orchestrator Tier1, lane1, namespace611000000+. Conservative UTC start **2026-10-30T08:53:09Z**, four-hour deadline12:53:09Z; research cutoff12:28:09Z reserves the final25minutes. UTC elapsed is charged as measured awake time on this owner-described nonsleeping Mac. CLOCK records every stage boundary and checkpoint. Stage1 complete08:56:28.499Z (199.499s from start, under45minutes), Stage2 authentication08:57:21.675–08:57:21.691Z (under10minutes), pilot7.899s (under40minutes). The main and validation checkpoints are preserved in CLOCK and MAIN_CHECKPOINT/REPLAY. No helper remains after delivery.

One active worker, numerical libraries one thread, Node single-thread flags, inherited nice>=10, and absolute `/Users/vycdev/eyeloop/venv/bin/python`. All new task/temp/cache/bulk writes stay in this repository, with bulk in ignored generated/. No agents, packages, downloads, game/save/login, private fixture, historical answer, Eye body/read/hash/fit, unrelated-process intervention, settings/power/event logs, external post or contact. No research outputs of547/595/600–605 or later steps were consulted. Pending ledger prose is handled only administratively after research is sealed. Supplied public source prose is known by construction and is not recovered text. The98%-plus-proven-equivalence recovery gate is unchanged and untested; no cipher SIGNAL, family exclusion or Tier2 promotion.

INPUT_AUTH_BEFORE_CONTROLS authenticates77 reused inputs, including all65 inputs pinned by599 and12 named top-level implementation/theory/menu files, before any carrier is drawn. All original/copy bytes and hashes pass. AUTHENTICATION repeats that check before pilot, including every599original pin. Source remains TB3/A+BE3 with fresh namespace seeds; the nine copied books are byte-identical. Only explicitly adapted files differ; FREEZE and MAIN_FREEZE pin the final executable settings. The old599receipts and deliver599.py remain untouched.

## Authorized preparation changes and controls

PROTOCOL was written before control groups. It retains599's theorem, menu, SND_0/WEAVE_2/BRIDGE_2/LIFT_2 definitions, five floors18/13/69/119/25 with zero triangle conflicts, corner, shape, source and verdict order. Every renderer uses the same frozen arm/null list. FORMAT_REPAIR proves the old failing fixture has identical values and an identical table-line multiset; the repaired serialized rerender is byte-identical. **One formatting repair, zero logic/numerical repairs**. The new budget permits one logic/numerical fix-and-rerun and at most three formatting-only repairs. The runtime-only64/128 rule and report-only guard-off contrast are recorded before groups.

The independent pull-deck and inverse-location encoders agree on85,932binary toy words /688,296characters with zero doubles. Covariance controls cover15,288prefix/common-word paths,45,864post-settling ticks,91,728bank checks, zero relabelling violations and zero deck-map changes. Guard controls add3,069toy words /24,582ticks,6,742bank firings /3,371selected substitutions, zero pre-firing discrepancies or deck differences. Guard-off covariance has9,408paths /28,224post-flush ticks, zero output-map violations or deck-map changes. These enumerate declared words for seeded toy keys, not all possible keys; the frozen theorem covers admitted structural tapes.

Eight full1027-character originals (four structural arms, K0, LF4-TC6, QT and QT-NG) plus seven actual own protected-block nulls pass both unchanged detectors, full counting and independent physical re-encryption/decode. QT-NG has26doubles in this control and both detectors accept it; the contrast is measurable. NG has no null, kill, selection eligibility or weight change. Other controls have zero doubles. The null preserves detected blocks under one common feasible label permutation, opening/fork sites, body histograms and no doubles; its2048proposals do not certify uniform mixing.

Before pilot,36legacy serialized full-row fixtures plus72expanded fixtures exercise every main verdict at both64and128groups for every actual structural arm. Five full-row guard fixtures exercise the ordered main-cause/contributes/not-main/unresolved/void branches. Actual validation, aggregation, paired tests, finalization, weights, table rendering and JSON-to-report comparison pass, including reversed dictionary order. Offset remains report-only for the five-floor corner. Arithmetic fixtures are not physical carriers or empirical power evidence.

## Pilot and frozen size

Both16-group paired binding gates pass: K0-minus-null noncommutation mean−449.8125, exact two-sided sign-flip **p=.00006103515625**; QT-minus-K0 occupancy1–4 mean−.0928819444, the same exactp. Observed-effect planning counts are7and6groups, qualified plug-in normal80% estimates. No arm doubles or FLOOR_KILL. PILOT_TABLE/FEATURES/LANGUAGES retain all16selection groups per arm and reference.

Before aggregating any pilot floor or ranking, measured7.899339seconds over240rows gives doubled worst-case main forecasts **109.537505s for128groups and54.768752s for64groups**, versus12,629.636237research seconds remaining. MAIN_SIZE_FREEZE therefore chooses128from runtime alone. Frozen582ranking distances: BRIDGE_2 .651500, SND_0 .673682, LIFT_2 .674321, WEAVE_2 .678743. The top three include the mandatory surviving SND. WEAVE is unselected, not killed or retuned. Fresh main seeds are distinct from control and pilot seeds; all arms share their trial source/core key, and QT/NG share identical mechanical keys with only the guard flag changed.

## Main card and verdict

Medians below are medians across whole groups; floor hits, joints and corners are counts. P/X/C/NC/T denotes passages/extras/closures/noncommuting/triangle. The corner requires all FIVE floors jointly, S2in[45,95], occupancy1–4≤6/144 and5–8≥8/144; the offset floor≥4is reported separately.

{comp}

The complete MAIN_TABLE includes every reference and own null. MAIN_FULL_CARD and MAIN_LANGUAGE_FULL_CARDS report every floor/binding floor, five/six joints, exact corner interval, S2/E8, all five occupancy bins, group and pooled rise, pooled first-eventH, flatness all/b/bc, fixed41/42initial-class fractions and Pearson statistics, offset distributions,13-run rates and synthetic E1/W1mask summaries. MAIN_LANGUAGES contains full English/Finnish summaries; MAIN_FEATURES retains every98-bit mask and MAIN_SUMMARY every mask-position count. Both13-run and mask are report-only. PASSAGE_LOSS gives whole-group paired95%detected-passage losses versusK0 overall and by language; loss is descriptive rather than a queue-trim or guard-specific certificate.

All three retained structural arms and their own nulls have zero corners, so the null-reach branch fires on the explicit zero ties. SND_0 preserves many floor hits but its medianS2=20 is below45 and its5–8occupancy=.013889 is below8/144; exact covariance alone therefore does not reach the requested corner. The finalizer tests kills first, then own-null corner reach (including zero ties), then candidate, partial, floor-tradeoff and none in the frozen order. Best-arm exact tests and weights are in VERDICT; it is **{verdict['verdict']}**, with **{verdict['weights']}**. A higher raw corner count alone cannot qualify PARTIAL. Candidate threshold is14/128corners, paired one-sidedp≤.05above bothK0andownnull, and joints no more than5percentage points belowK0. Whole groups are the uncertainty unit; this remains conditional on the fixed source/key prior.

## Direct guard answer

Primary triangle-floor hit GAP=K0−QT is **{g['gap_K0_minus_QT']:.6f}** per group; EFFECT=NG−QT is **{effect['mean_difference']:.6f}**, paired whole-group bootstrap95% **{effect['bootstrap95']}**. The first matching ordered branch is **{guard['verdict']}**. Secondary five-floor joints: GAP **{gj['gap_K0_minus_QT']:.6f}**, EFFECT **{gj['effect_NG_minus_QT']['mean_difference']:.6f}**,95% **{gj['effect_NG_minus_QT']['bootstrap95']}**, branch **{gj['verdict']}**. Raw triangle-agreement contrasts are also saved, distinguished from binary floor hits.

QT-NG produces **{d['total']}doubles**, **{d['mean']:.6f}per group** (median{d['median']},range{d['range']}), in **{d['groups_with_doubles']}/{d['n']}groups**. Doubles are not a direct floor penalty: no floor predicate tests them. They can themselves change repeated-label strength and diversity, create/remove detected isomorph blocks and alter distinct-label triangle support, so they can raise or lower counted floors. This direct contrast measures the total effect of switching the guard off, including its resulting doubles. It does not isolate an imagined no-double version of the same unguarded reader.

The structural-arm contrasts are means with10000fixed-seed paired whole-group percentile95%intervals:

{chr(10).join(contrast_lines)}

These structural arms change **action, reader and delay together**; only QT_TC6_3_NG isolates the guard. Exact unguarded covariance is not a numerical floor-rate theorem. Queue trimming, restricted readers, action-dependent label diversity, accidental blocks, detector quality filters and source edits remain relevant to the structural-arm comparison.

## Validation and delivery

REPLAY reproduces every saved control/pilot/main packet byte-for-byte and independently physically re-encrypts/decodes **{replay['roundtrip_characters']}supplied plaintext characters** across all original packets. Null constraints are replayed on every null. A separate slow detector rebuilds **{replay['slow_recount_blocks']}whole group blocks /{replay['slow_recount_passages']}detected passages**, including every main encoder/null in the first two trials. Independent iterative cycle/triangle/noncommutation and lag/occupancy counters exactly match all floors and all five bins. An empty rebuild deletes/recreates both cohorts' tables, language tables, summaries and features from saved rows; bytes and both verdicts match. Shared public source and inherited detector assumptions remain qualifications; deterministic replay is not external independent replication.

REPRODUCE gives exact commands and GENERATED_MANIFEST pins ignored sources, packets, fixtures, logs and replay. Lane1delivery folds all pending idea-row handoffs present after research is sealed, adds this run's Tier1rows, updates README and the five-sentence daily summary, then rebuilds/tests the research map and checks the staged artifact budget. No AGENTSsection is added.

NEXT: Diagnose which frozen structural-arm mechanism suppresses S2 below45 by measuring action strength at fixed reader and delay on fresh synthetic groups, without Eye fitting.
'''
 (ROOT/'notes/MARATHON32_RERUN_20261030.md').write_text(note)
 clock('delivery_reports_checkpoint',True)
if __name__=='__main__':main()
