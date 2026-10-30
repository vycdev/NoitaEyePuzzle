"""One-shot authorized lane1 documentation and administrative intake, after research stop."""
from common599 import *
import re
import study599 as T

def fold():
 ledger=ROOT/'notes/IDEAS.md';text=ledger.read_text();receipts=[];chunks=[];dest=G/'administrative_handoffs';dest.mkdir(exist_ok=True)
 for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  raw=p.read_bytes();(dest/p.name).write_bytes(raw);s=raw.decode('utf-8-sig')
  # Links in pending notes are one directory below the ledger. Plain evidence
  # path strings are preserved verbatim; only explicit relative markdown links move.
  def link(m):
   target=m.group(2)
   if target.startswith('../../'):target=target[3:]
   elif target.startswith('../') and not target.startswith('../results/'):target=target[3:]
   return '['+m.group(1)+']('+target+')'
  s=re.sub(r'\[([^\]]+)\]\(([^)]+)\)',link,s)
  chunks.append('### Administrative import '+p.stem+'\n\n'+s.strip()+'\n')
  receipts.append(dict(path=str(p.relative_to(ROOT)),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),scope='Administrative only; no referenced research output opened or used in599. Original result/qualification/next proposal retained.'));p.unlink()
 if chunks:text+='\n## Step599 delivery administrative handoffs\n\nThese handoffs were filed after the599 research stop. They did not change its frozen theory, arms, controls or verdict.\n\n'+'\n'.join(chunks);ledger.write_text(text)
 save('LEDGER_FOLD.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),files=receipts,count=len(receipts),administrative_only=True))
 return len(receipts)

def main():
 clock('stage5_delivery_before',True)
 E=json.loads((D/'ENCODER_CONTROLS.json').read_text());I=json.loads((D/'ISOMORPH_CONTROLS.json').read_text());M=json.loads((D/'MENU.json').read_text());P=json.loads((D/'PROTOCOL.json').read_text());B=json.loads((D/'BITS.json').read_text())
 menu=['|ID / persona|Frozen rule|Novelty and nearest prior|Mechanical action bits / inferred bits|','|---|---|---|---|']
 for r in M['rows']:
  cites='; '.join(f"[ledger line {x['line']}](IDEAS.md)" for x in r['citations'][:2]);menu.append(f"|{r['id']} / {r['persona']}|{r['rule']}|{r['novelty']}: {r['nearest']}. {r['novelty_reason']} {cites}|{r['mechanical_action_bits']}; 0 inferred|")
 note='''# Marathon32: structural no-double strong actions — step599

**FAILED_CONTROL. No readable unknown text appeared or was sought.** The mathematical missing corner exists: a 41-site reader allows a full **41 disjoint swap pairs per letter**, with no last-output guard and exact covariance after its queue settles. An 83-site universal reader cannot forbid doubles this way. The experiment stopped before its power pilot because the complete serialized finalizer failed after the single permitted fix-and-rerun. **There is no pilot or main cohort, empirical best arm, guard-effect estimate, candidate, floor-rate conclusion or family-weight change.**

## Scope, clock and binding stop

Owner/orchestrator Tier1, lane1, namespace599000000+. UTC start **2026-10-30T08:23:17Z**, hard four-hour cap12:23:17Z, research cutoff11:58:17Z with the last25minutes reserved for delivery. All elapsed UTC seconds are conservatively charged as awake time on the owner-described nonsleeping Mac. Stage1 freezes08:36:34Z at797.779seconds (<60minutes). Stage2 starts08:36:39Z and stops08:38:52Z at935.255seconds (<40minutes). No Stage3 or4 group was drawn. Delivery checks stay inside the same cap; [CLOCK](../results/marathon32_structural_no_double_20261030/CLOCK.jsonl) records stage boundaries.

One numerical worker, one numerical thread, absolute `/Users/vycdev/eyeloop/venv/bin/python`, Node single-thread flags, and inherited nice>=10 verified before numerical child launches. No agents, installs or downloads. All temporary/cache/bulk storage is local ignored generated/. No helper remains. The copied548/582 TB3/A+BE3 source and nine pinned public books are unchanged. [INPUTS](../results/marathon32_structural_no_double_20261030/INPUTS.json) pins all65 historical inputs and their task-local copies; code is under vendor/, public text copies under generated/public/. Supplied source texts are readable by construction and are not recovered unknown messages.

Only prompt-published Eye rates/counts were used. No Eye body/array/file hash/fit, private fixture, historical answer, game/save/login, other-process intervention, settings/power/event log, external post or contact was accessed. Referenced running-step outputs547/579/581/588/589/592/593/594 were not consulted for research. Delivered pending prose is folded administratively only after the research stop; no referenced output is opened. The98%-plus-proven-equivalence recovery gate is unchanged and untested. No AGENTS.md section was added.

## Stage1a: sharp capacity, entropy, covariance and flatness

[THEORY](../results/marathon32_structural_no_double_20261030/THEORY.md) gives the exact reachable-transition criterion. Under pull convention `D_next=D∘S∘T_b`, an emitted site r is unreadable next exactly when `(S∘T_b)^-1(r)` lies outside the actual next bank. When old/next bank sites and actions can vary independently over R, the bank-universal condition is `R∩S(T_b(R))=∅` for every legal b, including a blank commit. For correlated smaller banks the transition-specific condition remains exact; the union-bank condition is sufficient, not falsely called necessary.

Take `R={0,2,...,80}`, common S=shift+1 on83 sites, X=R and Y=X-complement. Match20 pairs in X and21 pairs in Y: **41 pairs**, attaining the universal floor(83/2) disjoint-pair upper bound. This exceeds the old public RAIL two-pair action. There is also one admissible bridge port81: exchange it with any X site, match the remaining40 X and maximally match the other41 Y. With all83 sites in the next bank, every emitted card is reachable; no permutation can satisfy the universal condition. Generally2|R|<=83 is necessary.

The rail-only tape has **166.878416 formal action bits per letter**, as does the bridge family. Their disjoint union has167.878416bits; restriction from all maximal83-site matchings costs40.504293bits per letter. The initial deck has413.899301formal naming/gauge bits. Public structural rules cost zero secret bits; the actual namespace/trial-derived sampler has at most32 effective random seed bits per whole key, not thousands of independent action bits. No bits were inferred. [BITS](../results/marathon32_structural_no_double_20261030/BITS.json) retains the exact formulas and EN/FI totals.

For any common queue state, `E=σD` implies `EU_b=σDU_b` and equal read-site functions imply exact output relabelling. A d-letter FIFO agrees after d common decoded letters, so covariance is exact from the next emission, with **no guard exception**. A length-L copied block guarantees only its last max(0,L-d) outputs; all passage quality/support conditions still require redetection. For an isolated single unequal fork the sum reader gives zero returns for the next d ticks, while multiple unequal inputs may cancel. Removing the guard therefore removes its specific covariance failure. It does not prove all measured floor loss is caused solely by trimming: read-site restriction, action-dependent label diversity, accidental passages and detector quality filters still affect floor rates. Guard-only causality cannot be identified by changing action/reader/delay together.

Under uniformity inside fixed label classes41/42, equality background is `wFF/41+wNN/42`. A marginal F mass p has collision mass `p²/41+(1-p)²/42`; its excess Pearson contribution is `n·83²·(p-41/83)²/(41·42)`. The instrument records fixed-initial-class F fractions and exact two-class Pearson statistics under all/b/bc masks. The rail restriction alone need not induce a permanent output class: S transports labels between site classes. Marginals averaged over a uniform initial labelling are1/83, while finite-key bias and cross-body correlations can persist. No flatness or uniform-within-class assumption is silently imposed.

## Stage1b/c: menu and pre-group selection

**12 mechanisms, six scoped new, four unused roles.** Hydraulic spool-valve designer; basketry base-weave planner; tubular-key locksmith; harp pedal technician. These are one executor's perspectives, not delegates. Railway, Jacquard, compositor and canal suggestions were rejected as reused in M8B/M9/M30; all M31 exclusions are honored. Novelty is the concrete mechanical prior relative to reviewed repository laws, not worldwide novelty or a new abstract cipher family. [MENU](../results/marathon32_structural_no_double_20261030/MENU.json) retains rule, nearest-prior citations/excerpts, novelty reason, mechanical/deduced bits and covariance proof for every row; [NOVELTY](../results/marathon32_structural_no_double_20261030/NOVELTY.json) pins the review. Unselected ideas have zero empirical coverage.

'''+ '\n'.join(menu)+'''

All declared menu laws either preserve a bank-avoiding update or have a public capacity rejection; THREE_SHED cannot encode FI30 and is catalogue-only. At least six valid designs forbid doubles structurally without consulting last output. All four retained families have a finite queue-flush covariance proof and Stage2 exhaustive checks.

The first retained arm is **SND_0**, the maximal41-pair structural tape. Its delay minimizes the predeclared predictive distance over{0,2,3}. Other retained arms are **WEAVE_2, BRIDGE_2, LIFT_2**; at most four controls arms and at most three prospective main survivors. The isolated-fork/uniform-common-letter forecast is explicitly a mathematical surrogate, not a fitted TB3 whole-card expectation or floor-rate prediction. It uses256 paths per EN27/FI30 and a separate599010000namespace. SND predicted distances for d0/2/3 are.317610/.441356/.499837; the fixed-family ranking is WEAVE_2(.221344),SND_0(.317610),BRIDGE_2(.496671),LIFT_2(.499388). Exact unrounded values are in [PREDICTIONS](../results/marathon32_structural_no_double_20261030/PREDICTIONS.json).

[PROTOCOL](../results/marathon32_structural_no_double_20261030/PROTOCOL.json) freezes five floors18/13/69/119/25 with zero triangle conflicts; S2[45,95]; occ1–4<=6/144 and5–8>=8/144; offset report-only; six-floor joints also reported;582 shape distance; both binding16-group paired power tests; kills; top-three selection retaining SND; all verdict branches and weights. A merely higher corner count cannot qualify PARTIAL. FLOOR_TRADEOFF changes no weights; NONE would be Heavy+1,Unknown−1. FAILED_CONTROL changes none. The stage1 seal predates full-size controls; the single recorded preparation patch changes no model, framing, source, seed, rule or criterion.

## Stage2: passed mechanics, failed finalizer

The task-local JavaScript pull-deck encoder and separately implemented Python inverse-location encoder agree on **85,932 exhaustive binary words /688,296 characters**, every length0..9 and every queue over{blank,0,1}, for each declared seeded toy key at N7,N8,N9. Every word is checked for doubles: **zero**. This exhausts the declared words/contexts, not all keys; the theorem covers all admitted tapes and label-equivariance extends checks to every initial label permutation.

There are **15,288 prefix-pair/common-word paths**,45,864post-settling output ticks and91,728bank-entry checks, **zero relabelling violations and zero deck-map changes**. An independent inverse-output partial-bijection census matches all paths/ticks with zero conflicts. No counterexample was repaired or excluded. [ENCODER_CONTROLS](../results/marathon32_structural_no_double_20261030/ENCODER_CONTROLS.json) and [ISOMORPH_CONTROLS](../results/marathon32_structural_no_double_20261030/ISOMORPH_CONTROLS.json) retain counts/digests.

**Seven unique full1027-character originals plus seven own protected-block nulls** traverse both inherited detectors, complete counters, decode and independent physical re-encryption:7,189characters, zero doubles. Each structural arm's all-site no-double condition and zero guard activity pass. The null preserves openings/fork sites, body histograms and every detected block under one common feasible label permutation; its2048proposals do not certify mixing or uniformity. [PHYSICAL_CONTROLS](../results/marathon32_structural_no_double_20261030/PHYSICAL_CONTROLS.json) is the construction-backed control receipt. CONTROL_AGGREGATES and CONTROL_TABLE are **balanced schema copies of each one physical group**, not two independent groups or experimental rates. They must not be read as pilot/main evidence.

The first attempt passed mechanics and physical/null comparisons, then raised a tuple-key mask lookup error during aggregation. An overly broad preparation replacement had expanded two scalar E1/W1 lookups while extending CSV fields. The **one documented fix-and-rerun** restored these lookups and narrowed the generator replacement; the failed code, log and physical set are preserved under generated/failed_control/. The complete encoders/isomorph/physical controls passed again. [CONTROL_FIX](../results/marathon32_structural_no_double_20261030/CONTROL_FIX.json) identifies the two changed source files; no scientific setting changed.

The subsequent full serialized finalizer rehearsal **failed on its first SND_0_DOUBLES_KILL fixture**: aggregate insertion order differs from sorted JSON key order, and the actual table renderer iterates that order. The reloaded table has K0 before SND_0 rather than after it. **Arithmetic values and the table-line multiset are identical**, but the required complete JSON-to-report check fails. Other verdict branches were not reached and are not claimed passed. The frozen rule explicitly says an uncorrected second failure after the one fix is FAILED_CONTROL. No additional repair or pilot is permitted in this run. [FINALIZER_FAILURE](../results/marathon32_structural_no_double_20261030/FINALIZER_FAILURE.json) preserves the exact diff and rule.

## Stages3/4: not run under binding rule

**0 pilot groups,0 main groups.** The blocker is the frozen control-stop rule, not missing data, an implementation left unbuilt, runtime or a failed arm. There is no needed-group planning number without a pilot and no UNPOWERED claim. PILOT/MAIN tables and checkpoints explicitly say NOT_RUN_RULE_STOP; all four arms remain control-only, none selected for main.

Consequently the requested best-arm five-floor/binding-floor/joints/corner interval, S2/E8/occupancy comparison against K0/null/LF4/QT, six-floor/offset distribution, all/b/bc flatness and two-class population summaries, shape significance, run13/mask rates and detected-passage-loss intervals are **not estimated**. No single physical control or predictive surrogate substitutes for64fresh groups. The direct guard question is **unanswered empirically**: exact covariance succeeds without a guard, but this run cannot say whether triangle hits/joints rise relative to QT_TC6_3 or whether S2 and early suppression survive. It neither establishes nor refutes the guard as the cause of the historical floor gap.

## Delivery and preservation

[REPLAY](../results/marathon32_structural_no_double_20261030/REPLAY.json) authenticates all65original/copied pins, regenerates all14unique physical original/null carriers byte-for-byte and independently re-encrypts/decodes7,189characters. The exact finalizer failure is reproduced with identical table-line multisets, without repairing it or drawing new groups. [REPRODUCE](../results/marathon32_structural_no_double_20261030/REPRODUCE.md) gives commands and the expected stop; [GENERATED_MANIFEST](../results/marathon32_structural_no_double_20261030/GENERATED_MANIFEST.json) pins ignored public copies, failed/current controls, arithmetic fixture, logs and replay. No completed/growing AGENTS section or historical input is changed.

Lane1 folds all pending rows present at delivery, retaining original qualifications and changing only explicit relative link depth. This is administrative work after research stop; source-law/other-lane outputs do not inform this study. README, the five-sentence daily summary and existing fingerprint research-map node are updated; map tests and staged artifact budget are required before commit/push.

NEXT: Make the serialized full-card table renderer deterministic in row order, then rerun the complete frozen Marathon32 controls and power pilot in a new authorized step before any main cohort.
'''
 (ROOT/'notes/MARATHON32_STRUCTURAL_NO_DOUBLE_20261030.md').write_text(note)
 count=fold()
 ledger=ROOT/'notes/IDEAS.md';old=ledger.read_text();start=old.index('\n## ')
 daily='''On October 30, 2026, we proved that a forty-one-site reader can use forty-one swap pairs per letter and forbid adjacent repeated symbols without checking its previous output.
Twelve proposed mechanisms included six new concrete rules, and four passed their mathematical and small-message checks.
Two independent encoders agreed on 85,932 test words, with no adjacent repeats or failures of the predicted relabelling after the queues settled.
The run stopped before its larger experiment because its report failed a serialization check after the single allowed repair, so it produced no measured improvement, readable unknown text or change in family weights.
We also filed incoming lane reports with their original limits, and the next task is to make the table order reproducible before repeating the frozen controls and power pilot.
'''
 lines=['\n## Step599 Marathon32 — structural no-double strong actions\n','|Date / Tier / ID|Hypothesis and test|Result and limits|','|---|---|---|']
 lines.append('|2026-10-30 / Tier1 /599-theory|A strong bank-avoiding action can forbid doubles without a last-output guard and regain exact output covariance after its finite queue.|PROVED: maximum41disjoint pairs for41reachable sites;83-site universal bank impossible.166.878416formal rail action bits/letter; covariance exact afterd common letters. Two-class flatness formula retained. [Report](MARATHON32_STRUCTURAL_NO_DOUBLE_20261030.md).|')
 for r in M['rows']:lines.append(f"|2026-10-30 / Tier1 /IM32-{r['id']}|{r['rule']} {r['novelty']}; nearest {r['nearest']};0inferred bits.|"+('CONTROL_ONLY; independent mechanics pass, but FAILED_CONTROL before pilot/main; no negative family coverage.' if r['id'] in ('SND','BRIDGE','WEAVE','LIFT') else 'CATALOGUE_ONLY;0packets,0empirical coverage.')+' [Menu](../results/marathon32_structural_no_double_20261030/MENU.json).|')
 lines += ['|2026-10-30 / Tier1 /599-controls|Independent exhaustive encoders, covariance, real protected-block null and serialized whole-card finalizer.|85,932words/688,296characters;15,288paths/45,864settled ticks;0doubles or covariance failures.7originals+7nulls,7,189characters pass. First aggregation lookup fixed once; next sorted-JSON table-order mismatch triggers FAILED_CONTROL before pilot. No further repair.|','|2026-10-30 / Tier1 /599-verdict|Keep K0 floors and queued early suppression with strong guard-free actions; frozen five-floor corner and exact paired tests.|FAILED_CONTROL;0pilot/0main groups; no best-arm rates, guard-effect estimate, readable unknown text, weight change, cipher SIGNAL or recovery credit. All14physical carriers byte-replay and65pins pass. The binding report-control stop, not time/data, prevents later stages.|','\nNEXT: Make the serialized full-card table renderer deterministic in row order, then rerun complete frozen Marathon32 controls and power pilot in a new authorized step.\n']
 ledger.write_text(daily+'\n'+'\n'.join(lines)+old[start:])
 (ROOT/'README.md').write_text('''# Noita Eye Messages

**Unsolved; no readable Eye text or key recovered.** [Marathon32, step599](notes/MARATHON32_STRUCTURAL_NO_DOUBLE_20261030.md) proves that a41-site reader supports41disjoint swap pairs per letter with no adjacent doubles or last-output guard. Covariance is exact after the finite queue settles; an83-site universal bank cannot meet the condition.

Twelve mechanisms included six scoped-new rules. Four passed85,932word encoder checks and15,288settling paths with zero doubles or relabelling failures, plus seven full original/null controls. The run receives **FAILED_CONTROL** because a serialized report changed table row order after the single permitted preparation fix. No pilot/main cohort, empirical guard-effect answer or family-weight change follows.

Lane1's [ledger](notes/IDEAS.md) includes delivered handoffs with their original qualifications. See the [research map](research-map.html) and unchanged [98% plus proven-equivalence recovery gate](AGENTS.md).

Next: Make the serialized full-card table renderer deterministic in row order, then rerun the frozen Marathon32 controls and power pilot before any main cohort.
''')
 mp=ROOT/'data/research-map.json';data=json.loads(mp.read_text());n=next(n for n in data['nodes'] if n['id']=='fingerprint-catalogue')
 n['observed']+=' Step599 Marathon32 proves sharp41-pair guard-free tapes for41reachable sites (83-site universal reader impossible), with exact post-queue covariance. Twelve mechanisms/six new;85,932toy words and15,288settling paths have zero doubles or relabelling failures,7original+7null physical controls pass. FAILED_CONTROL before pilot/main: serialized table order differs after the single allowed preparation fix. No empirical floor/guard-effect estimate or weight change.'
 n['next']='Make the serialized full-card table renderer deterministic in row order; rerun the complete frozen Marathon32 controls and power pilot in a new owner-directed step before any main cohort.'
 n['evidence'].append(dict(path='notes/MARATHON32_STRUCTURAL_NO_DOUBLE_20261030.md',label='Step599 sharp guard-free capacity theorem; FAILED_CONTROL before pilot/main'))
 mp.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
 save('DELIVERY_CHECKPOINT.json',dict(status='DOCUMENTED_RULE_STOP',pending_folded=count,no_weights_changed=True,AGENTS_unchanged=True))
 clock('stage5_documentation_checkpoint',True)
if __name__=='__main__':main()
