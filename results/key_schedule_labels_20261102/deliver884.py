"""Build compact, answer-free report tables after both independent parts finish."""
from common884 import *
import csv,statistics,re
def csvfile(name,rows,fields):
 with(D/name).open('w')as f:
  w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore',lineterminator='\n');w.writeheader();w.writerows(rows)
def table(headers,rows):return '\n'.join(['|'+'|'.join(map(str,headers))+'|','|'+'|'.join('---'for _ in headers)+'|']+['|'+'|'.join(map(str,r))+'|'for r in rows])
def fmt(x):return '—'if x is None else f'{x:.4g}'if isinstance(x,float)else str(x)
def note():
 clock('report_before');a=read(D/'TABLES.json');power=read(D/'A_POWER.json');ar=read(D/'A_RECOUNT.json');b=read(D/'B_CURVE.json');br=read(D/'B_RECOUNT.json');wrong=read(D/'B_WRONG_TABLES.json');cat=read(D/'CATALOGUE.json');tiny=read(D/'B_TINY.json');cl=read(D/'A_CONTROLS.json');bc=read(D/'B_CONTROLS.json');rec=[]
 for arm in ('REF','CL9','CL3','CL1','CONJ','WALK','KEYW','SEED'):
  for text in ('SB3L','FSL'):
   name=arm+'_'+text;z=a['summary'][name+'/all'];p=a['comparisons'][name];v=z['median'];rec.append([arm,text,z['events']['LATE5'],z['events']['CMm5'],fmt(v['S2']),fmt(v['R']),fmt(p['two_sided_Fisher_vs_REF']['LATE5']),fmt(p['two_sided_Fisher_vs_REF']['CMm5']),fmt(p['null_p'])])
 ac=table(['Arm','Text','LATE5/128','CMm5/128','medianS2','medianR','pLATEvsREF','pCMvsREF','pairedpvsnull'],rec)
 bcells=table(['Source','L','Pass/4','SAT/4','maxseconds','nodesrange','deepestrange','correctrange'],[[kind,ell,sum(r['pass_case']for r in rr),sum(r['complete']for r in rr),fmt(max(r['seconds']for r in rr)),f"{min(r['nodes']for r in rr)}–{max(r['nodes']for r in rr)}",f"{min(r['deepest']for r in rr)}–{max(r['deepest']for r in rr)}",f"{min(r['correct']for r in rr)}–{max(r['correct']for r in rr)}"]for kind in ('GIBBS','PLAIN')for ell in sorted({r['L']for r in b['rows']if r['kind']==kind})for rr in [[r for r in b['rows']if r['kind']==kind and r['L']==ell]]])
 cases=table(['Case','Source/lang','L','Status','Nodes','Seconds','Deepest','Charactersright','Witnesses','Reencrypt'],[[r['id'],r['kind']+'/'+r['language'],r['L'],r['status'],r['nodes'],fmt(r['seconds']),r['deepest'],r['correct'],r['witnesses'],r['reencrypt']]for r in b['rows']])
 periods=[]
 for text in ('SB3L','FSL'):
  v=a['placements_and_CL1']['CL1_'+text];periods.append(f"{text}: median order{v['period_median']:g}, range{v['period_range'][0]}–{v['period_range'][1]}, same-clock ties{v['ties'][0]}/{v['ties'][1]}={v['tie_rate']:.6%}.")
 anchor=[]
 for step,v in a['REF_SB3L_anchors'].items():anchor.append(f"Step{step} {v['LATE5']['historical_count']}/{v['CMm5']['historical_count']} of1024: pilot two-sided Fisher p={v['LATE5']['p']:.6g}/{v['CMm5']['p']:.6g} (LATE5/CMm5).")
 nulls=[r for r in wrong['rows']if r['status']=='SAT'];readable='No readable text appeared on anything other than planted messages.'if not nulls else'Wrong-table witnesses require the separate plaintext readability inspection recorded below.'
 arithmetic=a['arithmetic'];first=[]
 for kind,ell in br['first_fail'].items():
  if ell is None:first.append(f'{kind}: no failing L in completed ladder.')
  else:
   rr=[r for r in b['rows']if r['kind']==kind and r['L']==ell];first.append(f"{kind}: first failingL={ell}, {sum(r['pass_case']for r in rr)}/4pass; deepest={[r['deepest']for r in rr]}, characters right={[r['correct']for r in rr]}, witnesses={[r['witnesses']for r in rr]}.")
 loop=[]
 for n,z in wrong['loop_estimates'].items():loop.append(f"{int(n):,}attempts: {z['sequential_days']:.5g}days serial or{z['two_workers_days']:.5g}days at two workers, using the observed median capped attempt cost. This is a lower/capped cost schedule when attempts are censored, not an estimate of exhaustive refutation completion.")
 text=f'''# Short action recipes and unknown deck labels — step884, lane1

{readable} The row-derived executor candidates are **PartA UNPOWERED** and **PartB {b['label']}**, for planner review. GIBBS UNLOCK_L={b['unlocks']['GIBBS']}; PLAIN UNLOCK_L={b['unlocks']['PLAIN']}. No Eye key bits were recovered, no actual-input recovery gate ran, and no family weights changed.

Start **2026-11-02T06:26:06Z**, four-hour hard end **10:26:06Z**. UTC elapsed is charged in full on this never-sleeping Mac. At most two single-thread numerical children/workers; historical sources and other clones stay read-only. Stage clocks/checkpoints are in [CLOCK.jsonl](../results/key_schedule_labels_20261102/CLOCK.jsonl). No helper remains after closeout. [Protocol](../results/key_schedule_labels_20261102/PROTOCOL.md) fixes labels and rules before the primary draws; every scientific fault control and operational pilot precedes its main path.

## The nearest earlier work and exact catalogue

The nearest ledger result is step406, [Marathon24 structured keys](MARATHON24_STRUCTURED_KEY_LATE_RETURNS_20261030.md). Its six full-size pilot recipes used K0, eight swaps and fixed naming, and stopped at FAILED_CONTROL without a main. The later [structured-key dose frontier, step419](STRUCTURED_KEY_DOSE_FRONTIER_20261030.md), stayed on that older K0 line and also stopped at its pilot gate. The map's nearest common-action entry is `hold-suffix-equalities`, a scoped fixed-hold exclusion requiring registered equal suffix actions; that premise does not exclude I_ARC recipes. Neither406nor419has a dedicated map node. This study changes only the row sampler on the rotating-naming machine. No independent-action search or language arm was restarted.

Each lawful action has three disjoint pairs in canonical14-site X and three in canonical13-site Y. H=C(14,6)*15*C(13,6)*15={cat['H']:,}, or30.1108037883nominal bits. REF has exactlyH^A row parameters:812.9917022834bits atA27 and903.3241136482atA30. CL9/CL3/CL1 haveH^9/H^3/H choices (270.9972340945/90.3324113648/30.1108037883bits). CONJ hasH base rows. WALK has13,032parameter tuples, not13,104: excluding the forbidden zero-offset pair removes72. KEYW uses every one of28,798unique available reference words, {math.log2(28798):.9f}bits; no padding, word-quality selection or outcome filtering. All28,798keyed order pairs are distinct. SEED has2^32parameters, not a proved2^32distinct schedule images. Full integer parameter counts are in [CATALOGUE.json](../results/key_schedule_labels_20261102/CATALOGUE.json).

REF and CL distinct rows follow ordinary independent occupancy, with possible duplicate sampled rows retained. Every CONJ and KEYW key hasA distinct rows over the tested alphabet. For WALK, the exact parameter-count distribution of distinct rows is{cat['WALK_distinct_rows']}; it follows the period lcm(14/gcd(vX,14),13/gcd(vY,13)). Realized row counts for every arm are in TABLES.json. These are nominal legal parameter counts under the stated prior, not recovered entropy or an assertion that a finite experiment seed ranges over every REF key.

SEED is a pseudouniformity control and never contributes to recipe or class labels. The stipulated claim that no card can exclude a seeded schedule assumes generator indistinguishability: distinguishing a specified generator is exactly the missing task, not an information-theoretic impossibility theorem for arbitrary finite generators. The recurrence matches sixteen values from a separately written JavaScript implementation. No seed loop was run.

## PartA controls, pilot and stop

All1,024full-size control keys (128per arm, balancedA27/A30) independently round-trip1,051,648characters, physically re-encrypt and have zero doubles. Eleven real-finalization fault cases are rejected, and nine serialized label fixtures cover every branch including no holding arm and SEED-only apparent success. Sixteen balanced historical source draws regenerate exactly, including source seeds, plaintext and hashes. The source models, book rotation, bank law, cyclic origin, frame, FIFO3, naming and observer thresholds are unchanged.

The pilot uses128fresh source draws per arm/text, paired source and bank/deck draws, with64own759channel nulls per nonREF cell. It produced2,944packets/rows. There is **no primary1024main**, so the following are descriptive pilot quantities, not a holding recipe claim. pLATE/pCM are the requested two-sample Fisher comparisons, despite pairing of the source/key draws; use them as pilot diagnostics. The null column is the paired exact discordant-sign p-value. All detailed raw bins, gaps2–12, R/J/M/largest, S2, E8, Omega/placements, passages, exact raw/merged closures, CMm, CMm5, LATE5/first failing clause, language splits and JOINT51 are in [TABLES.json](../results/key_schedule_labels_20261102/TABLES.json).

{ac}

{' '.join(anchor)} These are pilot anchor checks; the required fresh-main anchor check was not reached. SEED-versusREF pilot p-values are{a['SEED_vs_REF']}; every required event/text comparison is above.002. This is failure to detect a discrepancy at pilot size, not equivalence proof.

CL1’s fixed per-tick transition is measured after FIFO warmup. {' '.join(periods)} The complete per-key order histogram is retained; a single universal period would be false. Ties include all available same-clock positions1–64after the actual first fork, denominator saved, and are not conditioned on equal plaintext.

At1024against1024, 2,000stratified whole-rule bootstrap replicates under the literal half-REF alternative give{power['powers']}. Every live label needed.80. The half-rate rule places the tested point ratios at a decision boundary, and places ROWS_NEEDED at its statistical null boundary; increasing n cannot deliver80%power there. Shared REF is resampled once per replicate and the below-half calculation uses two-sample CP separation. A fixed or duplicated reference would be wrong. No more favorable alternative, threshold, live-label set or sample size was selected after seeing the pilot. The explicit owner power rule therefore gives **UNPOWERED** and prohibits the main. This is a rule-gated stage, not an incomplete implementation or a recipe rejection.

An independent previous-occurrence/BFS/oriented-cycle implementation checks519balanced/CMm5-selected blocks, including every fresh CMm5corner. All2,944packets were audited against every simple cycle through all nine bodies:0differences from their saved counters. A nine-body ring fixture gives0with the inherited eight-edge traversal and1with complete traversal. Production now supports all nine; no scientific pilot value changed. [A_RECOUNT.json](../results/key_schedule_labels_20261102/A_RECOUNT.json) reconstructs all rows and UNPOWERED once.

## PartB supplied actions, unknown initial labels

LU receives all27actions, the independent read bank and cyclic origin; only the specified initial label sites are unknown. It uses exact prefix motion, initial face-site bit masks, all-different matching and backward occurrence paths. Beyond decoded letters it unions the supplied actions as an optimistic relaxation. No language, source equalities, encoder state or unknown-action variables enter the solver input. Nested unknown label sets are seeded per plant. Literal PLAIN uses consecutive public-book text; GIBBS is880’s equality-conditioned source. Both useA27, with Finnishä/å→a,ö→o.

Eight tiny independent permutation catalogues retain exactly{[r['witnesses']for r in tiny['rows']]}witnesses; the corresponding distinct text counts are{[r['distinct_texts']for r in tiny['rows']]}. The catalogues enumerate24,24,720,720,40320,40320,40320,40320initial label permutations, including unused labels. Six deliberate faults pass through the real grader to FAILED_CONTROL. Five final-label fixtures include failure atL4. Four fresh full-size L4operational pilots all recover1027/1027characters before the main curve. The separate dictionary inverse and physical867re-encryption grade every complete selected witness; another face-location-array decoder checks one case per source/L in closeout.

The planner arithmetic checks out with its no-double convention: {arithmetic['no_double_cipher_bits']:.6f}ciphertext upper-count bits, {arithmetic['prefix_cipher_bits']:.6f}after the918distinct-prefix-node premise, versus{arithmetic['plaintext_bits']:.6f}plaintext bits. The apparent margins are{arithmetic['margins'][0]:.6f}to{arithmetic['margins'][1]:.6f}bits against{arithmetic['label_bits']:.6f}label bits. Without the no-double restriction, the raw count is{arithmetic['unconstrained_cipher_bits']:.6f}. These are upper counting bounds, not independent observed information, a mutual-information lower bound, a uniqueness theorem or a search result.

The main runs four fresh plants per source (twoEN/twoFI), shared across the nestedLladder,300seconds per case. Success requires at least98%characters, a complete legal key and exact physical re-encryption; partial traces never count. Each source stops at the firstLbelow3/4.

{bcells}

{' '.join(first)} Deepest is total decoded positions over the nine bodies. Characters right on an UNKNOWN row refer only to the saved best partial trace, never a recovered full plaintext. Full per-case receipts are in [B_CURVE.csv](../results/key_schedule_labels_20261102/B_CURVE.csv) and B_CURVE.json.

{cases}

The conditional unknown-bank and structural-null rung {'did not run because no source passed L83'if max(b['unlocks'].values())<83 else'is recorded in B_OPTIONAL.json'}. No null survival/rejection inference is assigned to a rung that did not run. If that rung opens, survival is not forced: each observed face must still occupy a bank site at every read.

## Wrong supplied tables, independently of the curve

Four further fresh plants, balanced source/language, each face16wrong legal tables (eightCONJ/eightSEED), all83labels unknown,30seconds each. The true plant tables areREF. CONJ candidates alter a sampled companion base matching; SEED candidates flip one seed bit of a sampled companion; both differ from their companions and from the true plant table. These are wrong-family candidate parameters, not recovered or altered parameters of a planted CONJ/SEED key. This limits extrapolation to the stated candidate/input law.

Refuted **{wrong['refuted']}/{wrong['n']}**; cappedUNKNOWN **{wrong['censored']}**; complete witnesses **{wrong['sat']}**. All-trial median/p90seconds={wrong['median_seconds']:.6g}/{wrong['p90_seconds']:.6g}; nodes={wrong['median_nodes']:.6g}/{wrong['p90_nodes']:.6g}. Every case’s maximum decoded prefix and decision depth are in [B_WRONG_TABLES.csv](../results/key_schedule_labels_20261102/B_WRONG_TABLES.csv); proof exhaustion returns at root, so maximum reached depth is the useful reported depth. A cap is never counted as refuted. {' '.join(loop)} {'The capped WALK-sized attempt schedule is about a week or less on this Mac; completing all unresolved attempts has no such bound.'if wrong['loop_estimates'][str(2**14)]['about_week_or_less']else''}

The separate closeout recount rebuilds both UNLOCKs, every character count, every success threshold, one decoded witness per tested source/L, the wrong-table refuted count and **{b['label']}** from the serialized rows. With no completed refutation, the distribution of actual refutation times/nodes/depths is unmeasured. No owner recovery gate or Eye run follows from this capability result.

## Scope, posthoc choices and closeout

The half-rate criterion was written with875/877rows exposed; recipe choices used the known pool sizes; theLladder was written after883. This study’s exact KEYW token rule, excluded-zero WALK correction, explicit conservative ratio test, half-rate power operationalization, wrong-table companion definition and per-source aggregation are operational choices recorded in PROTOCOL.md before their draws. The extra full-size Bpilot and all-nine-cycle implementation audit were verification additions, not new outcome selection rules. No threshold was relaxed.

A holding recipe would assume away30.11nominal independent action bits per letter; it would recover none of those bits and would not show that the eyes used the recipe. Here the main never opened. This study's texts still carry Eye-derived sites;881/882findings were not scientific inputs. This executor did not read or edit their results trees or wait for them. After the study finished, the required Git rebase brought in their pending ledger handoffs, which lane1folded verbatim administratively without experiment replay. The nearest previous K0 study is preserved, not regraded. The owner98%plus proven-equivalence gate is unchanged; source-conditioned synthetic label recovery supplies no actual-input authorization.

No raw Eye read/hash/fit, private fixture content/search/hash, game/save/login, external research post, contact, installation, unrelated-process intervention or system/power/event-log change occurred. One broader filename-only results discovery and all harmless import/JSON/clock fixes are disclosed in [REPAIRS.json](../results/key_schedule_labels_20261102/REPAIRS.json). Explicit syntax checks temporarily wrote an ignored task-root bytecode cache, now moved into generated/cache. Initial standalone compiler commands did not explicitly set local TMPDIR; their transient placement was not audited, and reproduction exports it locally. Retained bulk and caches are local. The first recount’s final aggregate assertion compared integer dictionary keys with JSON strings; all numerical checks had already passed, and the corrected rerun passed. The first source-compatibility selection accidentally included the oldF1Lwidth1cell; filtering by the fixedwidth0SB3Lscope restored the intended16exact replays without changing any current draw.

Compact code/receipts and exact regeneration steps are committed; bulk stays in ignoredgenerated/with a SHA256/size manifest. A fresh task-local bootstrap reproduces all12model hashes, all372witnesses and untimed counters of a tiny catalogue,144encoded bodies and six source draws. Lane1folds any pending IDEAS rows, updates the five-sentence daily summary and map, runs map tests/artifact budget, and commits/pushes. No AGENTS growth.

Unbuilt follow-ups, none started:

1. Freeze an off-boundary power alternative and a reachable-label definition, then repeat the recipe pilot and open a fresh main only if its whole-rule power passes.
2. Add incremental initial-label occurrence paths to LU, retaining every tiny catalogue witness and using no language or action search.
3. Build a finite recipe-parameter inference rung with labels/bank supplied, after a powered recipe study; do not reopen independent actions.
4. Replicate recipes on a separately frozen source that does not carry the Eye-derived sites, with no Eye key fitting.

NEXT: Freeze an off-boundary whole-rule power design for the short-recipe comparison before any fresh primary draw.
'''
 text=re.sub(r'(?<=\d)(?=(?!e[+-]?\d)[a-z])',' ',text)
 text=re.sub(r'\b(of|step|Step|per|all|at|with)(?=\d)',r'\1 ',text)
 text=re.sub(r'\b(All|At|Neither|nor|uses|produced|primary|canonical|or|and|not|removes|has|proved|own|order|ties|positions|needed|give|checks|is|enumerate|recover|physical|versus|the|to|against|least|after|until|for|away|owner|intended|face)(?=\d)',r'\1 ',text)
 text=re.sub(r'(?<=%)(?=[A-Za-z])',' ',text)
 text=text.replace('PartA','Part A').replace('PartB','Part B').replace('atA27','at A27').replace('atA30','at A30')
 for before,after in [('balancedA','balanced A'),('exactlyH','exactly H'),('haveH','have H'),('hasH','has H'),('hasA','has A'),('useA','use A'),('Finnishä','Finnish ä'),('twoEN','two EN'),('twoFI','two FI'),('theLladder','the L ladder'),('nestedLladder','nested L ladder'),('firstLbelow','first L below '),('failingL','failing L'),('cappedUNKNOWN','capped UNKNOWN'),('eightCONJ','eight CONJ'),('eightSEED','eight SEED'),('areREF','are REF'),('ignoredgenerated','ignored generated'),('the fixedwidth','the fixed width'),('oldF1Lwidth','old F1L width'),('above.002','above .002'),('needed.80','needed .80'),('witnesses;',' witnesses;'),('is{','is {'),('are{','are {'),('give{','give {')]:text=text.replace(before,after)
 (ROOT/'notes/KEY_SCHEDULE_LABELS_20261102.md').write_text(text)
 csvfile('B_CURVE.csv',b['rows'],['id','kind','language','book','L','status','pass_case','nodes','seconds','deepest','correct','witnesses','reencrypt'])
 csvfile('B_WRONG_TABLES.csv',wrong['rows'],['id','kind','language','book','arm','status','nodes','seconds','deepest','decision_depth','correct','witnesses','reencrypt'])
 write(D/'FINAL.json',dict(partA=ar['candidate_label'],partB=br['label'],unlocks=br['unlocks'],wrong_refuted=wrong['refuted'],wrong_n=wrong['n'],readable_nonplanted=bool(nulls),mainA_started=False,posthoc=['half-rate875/877','recipes know pool sizes','Lladder after883'],note='notes/KEY_SCHEDULE_LABELS_20261102.md'))
 checkpoint('report_complete',A=ar['candidate_label'],B=br['label'])
if __name__=='__main__':note()
