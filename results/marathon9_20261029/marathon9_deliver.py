"""Compact task-owned receipts, report and reproduction instructions."""
import collections,datetime as dt,hashlib,json,math,statistics,sys
from pathlib import Path
import marathon9_run as M

def bits():
    logfac=lambda n:math.lgamma(n+1)/math.log(2)
    actions=sum(math.factorial(83)//(math.factorial(83-3*k)*3**k*math.factorial(k)) for k in [8,9])
    cells={}
    for A,language in [(27,'EN'),(30,'FI')]:
        independent_sets=83*math.comb(83-A,A)//(83-A);readers=independent_sets*math.factorial(A)
        raw=logfac(83)+logfac(82)+math.log2(readers)+A*math.log2(actions)
        cells[language]=dict(A=A,deck_bits=logfac(83),common_cycle_bits=logfac(82),ordered_independent_reader_bits=math.log2(readers),per_letter_action_bits=math.log2(actions),raw_mechanical_upper_bits=raw,after_free_slot_gauge_upper_bits=raw-logfac(83),deduced_key_bits=0)
    M.save('KEY_BITS.json',dict(candidate='C3',formula='83! * 82! * [83/(83-A) * C(83-A,A) * A!] * [sum(k=8,9) 83!/((83-3k)! 3^k k!)]^A',qualification='Parameter-support upper bounds for the mechanical model, NOT key entropy, PRNG seed complexity or a count of distinct cipher functions. Reader-legality rejection and factorization duplicates can only reduce them. C3 is conjugation invariant, so its free slot gauge removes exactly83! parameter tuples. No actual key fitted; no newly deduced key bits.',cells=cells))

def compact():
    for label in ['PILOT_COMPLETED','MAIN_COMPLETED']:
        name=label+'_COUNTER_AUDIT.json';q=M.read(name)
        if 'rows' not in q:continue
        bulk=M.GEN/(name.lower());bulk.write_text(json.dumps(q)+'\n');rs=q.pop('rows')
        q.update(full_audit=M.pin(bulk),second_closure_calls=sum(r['second_closure_only_call'] for r in rs),all_card_thresholds_match=all(r['all_card_thresholds_match'] for r in rs),maximum_native_seconds=max(r['seconds'] for r in rs),maximum_nodes=max(r['nodes'] for r in rs),native_scope=8)
        M.save(name,q)

def build_receipts():
    p=M.read('PROTOCOL.json');e=M.read('ENCODERS.json');v=M.read('VALIDATION.json');bits();compact();final=[]
    for q in p['encoders']:
        i=q['id'];pilot=e['pilot'][i];full=e['cells'].get(i)
        final.append(dict(id=i,new=q['new'],nondeck=q['nondeck'],verdict=full['verdict'] if full else pilot['verdict'],pilot_n=32,main_n=128 if full else 0,failed=full['failed'] if full else pilot['kill'] if pilot['kill'] else ['six-arm cap'],pilot_medians=pilot['cheap_medians'],S2=full['S2'] if full else pilot['S2'],drop=full['drop'] if full else pilot['drop'],roundtrip_packets=32+(128 if full else 0)))
    M.save('FINAL_TABLE.json',dict(rows=final,counts=dict(collections.Counter(q['verdict'] for q in final)),new=sum(q['new'] for q in final),nondeck=sum(q['nondeck'] for q in final),packets=v['packets'],readable_Eye_plaintext=False))
    c3,brot,at=(e['cells'][i] for i in ['C3','BR','AT']);comparison={}
    for i in ['C3','BR','AT']:
        q=e['cells'][i];comparison[i]=dict(verdict=q['verdict'],failed=q['failed'],n=128,mean_displaced=q['displaced_mean'],b_tail=q['b_tail'],S2=q['S2'],drop=q['drop'])
    comparison['m16_saved_reference']=dict(n=256,verdict='joint FIT in step92',b_tail=dict(k=9,n=256),S2=M.read('REFERENCE_S2.json')['cells']['m16']['primary'],card=M.read('REFERENCE_CARDS.json')['cells']['m16'],calibration_mean=p['matched_support']['mean'],reference_redrawn=False)
    M.save('B1_COMPARISON.json',dict(cells=comparison,conclusion='Frozen joint verdict differs by action shape at matched mean displaced-point count: C3 passes, BR fails b/T_b, AT fails S2. Equal mean support alone is insufficient for this sampled comparison. This does not equalize spectral mixing, parity or Cayley length, or establish a universal shape exclusion.',calibration=p['matched_support']))
    roles=[
      dict(persona='Rubik speedcuber',difference='Small named commutator moves and disjoint 3-cycle sequences; earlier cryptanalyst commutators are explicitly overlap-flagged CC.'),
      dict(persona='Cable knitter',difference='Contiguous stitch rotations and local cable crossings, rather than marathon8b jacquard lift plans.'),
      dict(persona='Noita-era Lua table programmer',difference='Table insertion/repair and overwrite ring idioms; Lua occupations appeared in marathon3/4/7, so this is a new requested subperspective, not a new occupation.'),
      dict(persona='Contra-dance caller',difference='Two alternating legal sparse figure tables triggered by SPACE, rather than railway conflict locks or loom sheds.'),
      dict(persona='Printer compositor',difference='LIFO folded-signature imposition, rather than adaptive frequency rankings, phrase trie or phrase cache.'),
      dict(persona='Tide-table computer',difference='Sum of incommensurate harmonic components driven by letters; earlier two-pin-wheel mechanisms remain an acknowledged extension.')]
    M.save('OVERLAP_REVIEW.json',dict(personas=roles,new_scoped_encoders=7,claim='New exact mechanical scopes against reviewed repository, not worldwide novelty or six new occupations.',encoder_citations={q['id']:q['overlap'] for q in p['encoders']},read_notes=['IDEAS.md','MARATHON7_FINGERPRINT_20261029.md','MARATHON8B_20261029.md','MARATHON8_20261029.md','RAPID_FIRE_MARATHON_20261025.md','RAPID_FIRE_MARATHON_2_20261025.md','RAPID_FIRE_MARATHON_3_20261027.md','IDEA_MARATHON_4_20261027.md','IDEA_MARATHON_5_20261028.md','IDEA_MARATHON_6_20261029.md','FINITE_M_CARD_S2_20261029.md','S2_FULL_REJECTION_20261029.md','S2_REDTEAM_20261029.md','SPARSE_ACTION_SOLVER_20261029.md','KNOWN_PLAINTEXT_LADDER_20261029.md','CYCLE3_PROPAGATION_SOLVER_20261029.md','CYCLE3_R1R2_LADDER_20261029.md','NEAR_CLASS_COMPOSED_SOLVER_20261026.md','NEAR_CLASS_FORWARD_SOLVER_20261026.md','RING_ASSIGNMENT_SOLVER_20261027.md'],map_review=dict(path='data/research-map.json',relevant_nodes=['fingerprint-catalogue','fixed-insertion-known-plaintext-recovery','near-class-exact-plaintext-recovery-gate','idea-marathon-five-passage-groupoid']),closed_tests_not_rerun=['Exact old M08/M09','Old commutator prior as a new claim','Generic/sparse card-path CP benchmark','Uniform m12/m20 or N1/N2 variants','m16/full reference redraw','Old Eye probes']))

def report():
    p=M.read('PROTOCOL.json');e=M.read('ENCODERS.json');f=M.read('FINAL_TABLE.json');v=M.read('VALIDATION.json');s=M.read('SOLVER_PILOTS.json');b=M.read('KEY_BITS.json');clock=M.rows(M.OUT/'CLOCK.jsonl')
    fmt=lambda x:f'{x:.6g}'
    intervals=lambda q:f"{fmt(q['median'])} [{fmt(q['central95'][0])}–{fmt(q['central95'][1])}]"
    table=[]
    for q in f['rows']:
        spec=next(x for x in p['encoders'] if x['id']==q['id']);scope='main128' if q['main_n'] else 'pilot32'
        table.append(f"| {q['id']} | {spec['spec']} | {'yes' if q['new'] else 'extension'} | {q['verdict']} | {scope}: {intervals(q['S2'])} | {', '.join(q['failed']) or 'none'} |")
    shapes=[]
    for ident in ['C3','BR','AT']:
        q=e['cells'][ident];shapes.append(f"| {ident} | {q['displaced_mean']:.6f} | {q['b_tail']['k']}/128 | {intervals(q['S2'])} | {q['verdict']}: {', '.join(q['failed']) or 'all items pass'} |")
    pilots=[]
    for ident in ['S1','S2']:
        for n,q in s[ident]['cells'].items():pilots.append(f"| {ident} | {n} | {q['successes']}/8 | {q['median_seconds']:.6f} | {q['median_known_characters']:g} | {q['median_resets']:g} |")
    stage=lambda text:next(x['charged_seconds'] for x in clock if x['stage']==text)
    text=f'''# Idea marathon 9 — October 29, 2026

No readable Eye plaintext appeared. Twelve exact encoders, seven new scoped mechanisms, give **1 KILL, 5 PARTIAL, 1 CANDIDATE, 5 CUT, 0 UNTESTABLE**. C3, a matched-support disjoint 3-cycle deck, passes the frozen card-v2 plus S2 rule. This is conditional synthetic compatibility, not cipher identification, a new Eye SIGNAL, a key fit or recovery-gate credit.

The owner/orchestrator start is **2026-10-29 11:18:05 UTC**, with a hard 10,800-second measured-awake cap including delivery. The never-sleeping Mac charges max(UTC elapsed, venv-Python monotonic elapsed plus initial setup); no power/event logs or settings are used. The [protocol](../results/marathon9_20261029/PROTOCOL.json) froze before new plants, SHA-256 **{(M.OUT/'PROTOCOL.sha256').read_text().strip()}**. Namespace95,000,000; pilots95,010,000, main95,100,000 and tiny solvers95,200,000 plus fixed offsets are disjoint. All writes are lane3-owned; no shared ledger/map/README/AGENTS or other pending file is changed.

## References and frozen rule

**Oracles PASS:** four saved step92 m16 complete packet lines regenerate byte-for-byte; every card field, six IEEE float hex values and every S2/per-pair field rescores exactly. No fresh m16/full reference is drawn. Saved step92 receipts supply their distributions; its saved pilot m16/full supply power comparisons. [Oracles](../results/marathon9_20261029/ORACLES.json).

Four saved m16 keys have **114 letter actions /3,035 displaced points**, mean **26.62280701754386**. This is the frozen empirical calibration, not a population estimate. C3 mixes eight/nine disjoint 3-cycles (24/27 points); BR mixes run lengths26/27; AT mixes13/14 disjoint adjacent swaps (26/28 points). Each action's size is sampled once, then held fixed through reader-legality rejection, preserving the intended mean. [Calibration](../results/marathon9_20261029/CALIBRATION.json).

The primary source is unchanged, hash-pinned step76 `totalEye(trial,.6)` and all nine pinned public books, read only from lane1. Step90 key factory, card-v2 scorer, iteration58 detector and S2 implementation are imported unchanged. Every cohort is balanced English/Finnish, uses all nine books, pairs source draws across laws, and keeps every draw. Bulk packets are ignored and manifest-pinned.

JOINT requires every card scalar to contain its stored exact Eye value inside inclusive central95% ranks4/125 of128, every structure item to hit its threshold in>=13/128, no doubles, and S2=66 inside the same ranks4/125. Triangle hits also require zero timed failures. Drop-E1/W1=48 containment is descriptive. Only stored card values and supplied66/1,152 and48/1,120 are accessed; no raw/cached Eye array or new Eye statistic is read or hashed.

All12 pilots pass power: a two-sided MW contrast on six card scalars/S2 versus saved m16/full with Bonferroni14 per encoder, or all six structure items>=4/32. Cheap gates use the published m4..full expanded envelopes: flatness[-22.352483,354.420643], T_bc[4676.478568,10976.623139]. CC alone fails, at median T_bc=14570.532. No adjacent-double kill occurs. Frozen priority selects C3,BR,AT,LC,CH8,RG; five others are CUT, with no128-plant verdict invented. [Pilot](../results/marathon9_20261029/PILOT.json), [full table](../results/marathon9_20261029/ENCODERS.json).

The unchanged scope8 native counter and card scorer agree on every completed packet's closure/noncommutation thresholds. The initial audit stopped because native `above` can stop at relations>2380 before closures; **all plants and the partial initial score file were preserved**. A frozen [operational addendum](../results/marathon9_20261029/OPERATIONS_ADDENDUM.json) adds a closure-only call with relation flags disabled when necessary. Those flags do not enter closure DFS. No model, seed, threshold, decoder or score definition changed, and the original protocol/code pins remain unchanged.

## Six perspectives and twelve encoders

One executor used the requested Rubik speedcuber, cable knitter, Noita-era Lua table programmer, contra-dance caller, printer compositor and tide-table computer perspectives. Lua programming appeared earlier; this run uses table repair/overwrite idioms rather than the earlier RNG/GF2/interpreter focus. Cable crossings differ from jacquard lift plans; dance tables from railway grants; LIFO signature folds from phrase tries/caches. Tide harmonics and CC commutators are explicitly extensions. These are six requested perspectives, not six newly invented occupations. [Overlap review and exact cited IDEAS rows](../results/marathon9_20261029/OVERLAP_REVIEW.json), [catalog](../results/marathon9_20261029/CATALOG.json).

CH8,CH9,PS,TA,RB are **five non-deck laws**: each reconstructs an injective instantaneous bank, removes the previous face, and assigns the firstA entries in letter order. That construction prevents doubles. Their state is a chart/context, LIFO directive stack, periodic phase vector or short ring buffer; no evolving83-card deck is stored. Every decoder reconstructs the same pre-emission bank, identifies the unique letter and updates causally. All bodies reset.

| ID | Exact mechanical scope | New | Verdict | S2 median [central95] | Failed items / reason |
| --- | --- | --- | --- | --- | --- |
{chr(10).join(table)}

The seven new scoped priors/algorithms are C3,BR,AT,LC,RG,PS,BX; CH8/CH9,CC,TA,RB receive no novelty credit. The repeated full-card miss is **b in4/5 PARTIAL laws**. LC also loses every structure item; CH8 misses flatness and S2; AT misses S2 alone. CC is killed by transition concentration, not doubles. These outcomes concern the frozen key/source priors only.

## B1: action shape at matched displaced-point count

| Law | Mean displaced points | b>=110.904109589 tail | S2 median [central95] | JOINT |
| --- | ---: | ---: | --- | --- |
| saved m16 | 26.622807 calibration only | 9/256 | 102 [51–187] | FIT in step92 |
{chr(10).join(shapes)}

**The joint verdict depends on action shape in this frozen experiment; equal mean displacement is insufficient.** It does not equalize parity, Cayley length or spectral mixing, so it does not isolate every possible mixing property. C3's b interval is61.445205–111.851598, with only5/128 upper-tail plants; T_b is6614.104960–7132.208766. Its six structure hit counts are105,106,106,105,106,106 /128 and joint structure is{e['cells']['C3']['card']['joint'][0]}/128. C3's drop48 interval is**51–185**, so the descriptive pair-removal check fails despite the primary pass. This fragile margin needs fresh replication. [Shape comparison](../results/marathon9_20261029/B1_COMPARISON.json).

For C3, mechanical parameter-support upper bounds are **{b['cells']['EN']['raw_mechanical_upper_bits']:.3f} EN /{b['cells']['FI']['raw_mechanical_upper_bits']:.3f} FI bits**, or **{b['cells']['EN']['after_free_slot_gauge_upper_bits']:.3f}/{b['cells']['FI']['after_free_slot_gauge_upper_bits']:.3f}** after its free83! slot gauge. They are upper bounds, not entropy or a distinct-cipher count. Formula:83! initial deck ×82! common cycle ×ordered independent read banks ×[sum k=8,9 of83!/((83−3k)!3^k k!)]^A. Legality conditioning/duplicate factorizations can reduce this. **Deduced key bits:0.** [Key bits](../results/marathon9_20261029/KEY_BITS.json).

## B2/B3: safe repairs

LC emits D[r[a]], then literally computes **T_a composed D composed S**. If the emitted face occurs in the next read bank, take the smallest cyclic site rotation excluding it. The decoder finds a in the current bank, then repeats that same update and deterministic repair. It is doubles-free for every valid stream. Main128 gives0doubles,14,737 repairs, S2=47[14–101], b55.949772–109.009132, and all six structure hit counts0/128. JOINT is PARTIAL.

CH8/CH9 enumerate all83 entries of the old chart, readers first, remove the previous face and assign firstA to the letters; their exact decoders index that bank. Main CH8 gives0doubles,44,485 repairs, S2=11[3–50], and fails flatness,b,S2 while passing all structure frequencies. CH9 is CUT after32pilot plants:0doubles,11,243 repairs, S2=9[2–22]; its pilot card also misses flatness and b, with no main claim. Thus the repairs solve the double problem but do not jointly reproduce the card/returns. The two-regime RG has0doubles and S2=87[36–159], passing all structure items, but misses b.

## Five solver ideas and two bounded pilots

Ranked by estimated conditional plausibility divided by cheap implementation minutes: **S1 matched reset-prefix transport (.8/2), S2 one-face Hankel basis (.7/5), S3 permutation belief propagation (.2/60), S4 passage graph with local gauge potentials (.3/120), S5 swapped-crib commutator tomography (.01/30)**. The ranking is judgment, not a measured success probability. S5's crude<=8m support bound is vacuous at m16/N83, making it deliberately low priority. Exact methods, prior-row differences and limitations are in the pre-plant [solver protocol](../results/marathon9_20261029/SOLVER_PROTOCOL.json).

S1 uses matched known reset texts vb and avb: their last outputs x,y directly give U_a(x)=y in the initial-card gauge. It fills action rows with exact pairs, avoiding all card-path branching. S2 builds a binary Hankel table for one fixed ciphertext face; separating row/column bases identify finite-dimensional permutation action matrices, deck labels and reader vectors from shifted tables. Neither learner reads hidden key fields; the evaluator accesses them only after output sealing.

Tiny sizes11/13/17 have A5/6/7 and scaled m16 counts2/3/3. These pilots use a **chosen reset-crib oracle**, uniform synthetic letters, and a withheld256-letter body, so they are stronger than the natural two-reset-body input of step84. They test structural feasibility, not a replacement recovery benchmark.

| Method | N | Exact key functions | Median learner seconds | Median known characters | Median reset bodies |
| --- | ---: | ---: | ---: | ---: | ---: |
{chr(10).join(pilots)}

S1 completes24/24. S2 completes21/24; failures have row ranks12/13,15/17,14/17, retained without query-budget repair. Every returned key function replays all queried terminal observations, recovers256/256 held-out letters, passes exact all-word equivalence, and receives an evaluator-only planted-S membership certificate. That certificate is not an inferred common shuffle. Total per-method pilot envelopes including generation/evaluation are{s['S1']['total_seconds']:.3f}s and{s['S2']['total_seconds']:.3f}s, each below600s. [Pilots](../results/marathon9_20261029/SOLVER_PILOTS.json).

Historical step84 generic primary numbers are N11/440:6/8,median23.223105s; N13/624 andN17/952:0/8 at30s; sparse speedups1.57439x/1x/1x. Those are end-to-end process timings, whereas this table reports learner time, with different m, many resets and query costs. **No comparable speedup, gate pass or Eye applicability is claimed.** The next solver prerequisite is to measure whether ordinary nine-body plants actually supply the matched contexts/bases.

## Optional probes, validation and clock

| Stage D definition | Power pilot | Eye access | Verdict |
| --- | --- | --- | --- |
| No optional definition selected in primary freeze | NOT RUN | 0 | SKIPPED |

SKIPPED is not UNDERPOWERED or NO SIGNAL. No block null was generated and no raw Eye statistic was measured. [Probe protocol](../results/marathon9_20261029/PROBES_PROTOCOL.json).

All **{v['packets']:,} generated nine-message packets /{v['roundtrip_characters']:,} characters** round-trip, with zero doubles and correct range/length/opening geometry. All36 selected packet replays are byte-exact. An independent Python implementation using physical card positions decodes**{v['independent_physical_packets']} packets /{v['independent_physical_characters']:,} characters**, exactly matches repair counts and all S2 fields. Another32 seeded-random packets independently reproduce scalar/S2 values; maximum scalar difference{v['maximum_scalar_error']:.3g}. Every historical/model/source pin is preserved. [Validation](../results/marathon9_20261029/VALIDATION.json), [replays](../results/marathon9_20261029/SEED_REPLAY.json).

Stage A finishes at{stage('Stage A complete frozen checkpoint'):.3f}s (<1,200). B spans{stage('Stage B before pilot'):.3f}–{stage('Stage B complete checkpoint'):.3f}s, duration{stage('Stage B complete checkpoint')-stage('Stage B before pilot'):.3f}s (<6,000), including the preserved audit failure. C preparation interleaves B; conservatively charging from the before-main checkpoint gives{stage('Stage C complete checkpoint')-stage('Stage B before main'):.3f}s (<2,100); explicit C freeze/pilot checkpoints are also recorded. D takes{stage('Stage D skipped complete checkpoint')-stage('Stage D before optional decision'):.3f}s. Independent validation completes at{stage('validation complete checkpoint'):.3f}s. Delivery remains charged in [CLOCK.jsonl](../results/marathon9_20261029/CLOCK.jsonl).

At most one controller plus one awaited single-thread worker runs; all helpers exit. No packages/downloads, game/save/login, private fixture/historical answer, scratch search, external research post/contact, other-process intervention, system/power setting or power/event-log access occurs. The owner98%-plus-certified-equivalence recovery gate is unchanged and unattempted. [Reproduction](../results/marathon9_20261029/REPRODUCE.md), [bulk manifest](../results/marathon9_20261029/GENERATED_MANIFEST.json), [lane1 pending rows](pending/step95_IDEAS_ROWS.md).

NEXT: Replicate the frozen matched 3-cycle joint card-and-S2 fit on independent pinned English/Finnish books alongside m16, using synthetic packets only.
'''
    for before,after in {
        'All12':'All 12','All36':'All 36','all36':'all 36','another32':'another 32','Another32':'Another 32',
        'no128-plant':'no 128-plant','all83':'all 83','firstA':'first A','Main128':'Main 128',
        'gives0doubles':'gives 0 doubles','gives0':'gives 0','at median T_bc=14570.532':'at median T_bc=14,570.532',
        'bits:0':'bits: 0','in4/5':'in 4/5','of128':'of 128','ranks4/125':'ranks 4/125',
        'supplied66/1,152 and48/1,120':'supplied 66/1,152 and 48/1,120',
        'namespace95':'namespace 95','Namespace95':'Namespace 95','pilots95':'pilots 95','main95':'main 95','solvers95':'solvers 95',
        'N11/440:6/8,median23.223105s':'N11/440: 6/8, median 23.223105s',
        'andN17/952:0/8 at30s':'and N17/952: 0/8 at 30s','speedups1.57439x':'speedups 1.57439x',
        'withheld256-letter':'withheld 256-letter','Tiny sizes11/13/17 have A5/6/7':'Tiny sizes 11/13/17 have A5/6/7',
        'completes24/24':'completes 24/24','completes21/24':'completes 21/24','ranks12/13,15/17,14/17':'ranks 12/13, 15/17, 14/17',
        'recovers256/256':'recovers 256/256','below600s':'below 600s','are0.345s and8.317s':'are 0.345s and 8.317s',
        'decodes**':'decodes **','difference9.09e-13':'difference 9.09e-13',
        'at355.427s':'at 355.427s','spans364.597':'spans 364.597','duration330.586s':'duration 330.586s',
        'gives156.870s':'gives 156.870s','takes0.002s':'takes 0.002s','at983.475s':'at 983.475s',
        'owner98%':'owner 98%','free83!':'free 83!','reader bank, then':'reader bank, then'
    }.items():text=text.replace(before,after)
    text=text.replace('The primary source is unchanged,','For the right-action decks, emit D[r[a]] and update D to D composed with U[a], where U[a]=S composed with T[a]. The primary source is unchanged,')
    (M.ROOT/'notes/MARATHON9_20261029.md').write_text(text)

def pending():
    e=M.read('ENCODERS.json');f=M.read('FINAL_TABLE.json')
    lines=['# Step95 Tier1 rows for lane1 integration','',
      'We tested twelve new or repaired scrambling rules on artificial messages and found one rule with disjoint three-cycles that passes the joint card-and-return screen. Matching the average number of moved points did not make the three action shapes agree, and no readable Eye text or recovered Eye key appeared.','',
      '| Date / tier / ID | Hypothesis | Test | Result | Limits |','| --- | --- | --- | --- | --- |',
      '| 2026-10-29 / Tier1 / M9-oracles | Saved m16 references remain exact. | Four step92 complete packet byte replays and exact card/S2 rescoring. | PASS4/4; frozen displacement mean3035/114=26.622807. | No new m16/full reference draws; synthetic only. |']
    for r in f['rows']:
        q=e['cells'].get(r['id']);s2=r['S2'];failure=', '.join(r['failed']) or 'none'
        lines.append(f"| 2026-10-29 / Tier1 / M9-{r['id']} | Frozen {r['id']} encoder meets joint card-v2/S2. | 32pilot +{r['main_n']}main, exact decoder, zero doubles. | {r['verdict']}; S2 median{s2['median']} [{s2['central95'][0]},{s2['central95'][1]}]; failures {failure}. | {'New scoped mechanism' if r['new'] else 'Extension'}; source/key prior only, no Eye fit or recovery credit. |")
    lines += [
      '| 2026-10-29 / Tier1 / M9-B1 | Mean displacement alone determines joint fit. | Fresh128 each C3/BR/AT at means26.629934/26.634868/26.617325. | NOT SUPPORTED: C3passes; BRfailsb,T_b; ATfailsS2. b tails5/128,2/128,8/128; savedm16=9/256. | Shape-conditioned priors, not universal exclusions; C3drop48outside[51,185]. C3mechanical upperbits4131.798EN/4540.423FI after gauge; deduced0. |',
      '| 2026-10-29 / Tier1 / M9-solver-S1 | Matched reset-prefix transport avoids card paths. | N11/13/17,A5/6/7,m2/3/3;8cases each; chosen terminal reset-crib oracle. | Exact24/24; N17median.003973s,1911knownchars/336resets; all-word equivalence and256/256holdout. | Strong chosen-query input; no step84 speedup or owner-gate claim. |',
      '| 2026-10-29 / Tier1 / M9-solver-S2 | Binary Hankel bases realize deck actions. | Same24tinykeys, fixed8Nby8Nprefix/suffix budget. | Exact21/24; deficient ranks12/13,15/17,14/17; N17median.278582s. | Chosen reset queries; evaluator-only model-membership certificate, not inferredS. |',
      '| 2026-10-29 / Tier1 / M9-probes | Optional independent Eye probes. | Zero definitions selected in primary freeze. | SKIPPED;0rawEye reads. | Not NO SIGNAL or UNDERPOWERED; no new Eye statistic. |',
      '| 2026-10-29 / Tier1 / M9-validation | Physical codecs and stored scores are reproducible. | 1152roundtrips/1183104chars;36byte replays; independent physical decoder and32random score checks. | PASS;0doubles;36physicalpackets/36972chars; all source/model pins preserved. | Native audit early-stop adapter corrected without model/threshold change; bulk ignored. |','',
      'Report: [MARATHON9_20261029.md](../MARATHON9_20261029.md). Receipts: results/marathon9_20261029/. No shared ledger/map/README/AGENTS files changed.','',
      'NEXT: Replicate the frozen matched 3-cycle joint card-and-S2 fit on independent pinned English/Finnish books alongside m16, using synthetic packets only.','']
    (M.ROOT/'notes/pending/step95_IDEAS_ROWS.md').write_text('\n'.join(lines))

def reproduce():
    text='''# Reproduce marathon9 (step95/lane3)

Use a separate checkout of the delivered commit and Python3.12 with SciPy plus Node and clang++. No install or Eye array is needed. Keep all historical modules unchanged; their transitive code hashes, book hashes, four step92 reference bulk hashes and exact absolute paths are in PROTOCOL.json. The lane1 clone supplies read-only public books; lane2 supplies read-only step92 packets/scores. If an exact historical input is absent, document a blocker rather than replacing it. Do not write another clone.

Delivered protocols are immutable. For a clean replay, preserve them and their SHA files; empty only the task-owned generated directory and replace CLOCK_BASE/CLOCK with a new UTC/monotonic anchor under a fresh 10800-second cap. The run.py freeze command describes the historical freeze/oracles but MUST NOT overwrite delivered protocols. The bootstrap command below re-executes the oracle specification against the same saved step92 main files, compares all four complete lines and saved scores, and compiles unchanged scripts/repetition_counter_20261029.cpp into generated/marathon9_counter. Preserve the existing calibration 26.62280701754386. No new m16/full reference is drawn.

From repository root, with NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle, one numerical/UV thread and task-local TMPDIR/XDG_CACHE_HOME/Python caches:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B results/marathon9_20261029/marathon9_bootstrap.py
/Users/vycdev/eyeloop/venv/bin/python -B results/marathon9_20261029/marathon9_resume.py pilot
/Users/vycdev/eyeloop/venv/bin/python -B results/marathon9_20261029/marathon9_resume.py main
/Users/vycdev/eyeloop/venv/bin/python -B results/marathon9_20261029/marathon9_solvers.py run
/Users/vycdev/eyeloop/venv/bin/python -B results/marathon9_20261029/marathon9_bootstrap.py finish
node --single-threaded --v8-pool-size=1 results/marathon9_20261029/marathon9_validate.cjs
/Users/vycdev/eyeloop/venv/bin/python -B results/marathon9_20261029/marathon9_validate.py
/Users/vycdev/eyeloop/venv/bin/python -B results/marathon9_20261029/marathon9_deliver.py receipts
/Users/vycdev/eyeloop/venv/bin/python -B results/marathon9_20261029/marathon9_run.py manifest
/Users/vycdev/eyeloop/venv/bin/python -B results/marathon9_20261029/marathon9_deliver.py report
```

run.py is preserved byte-for-byte at its original protocol pin. resume.py fixes an operational native-audit issue: native `above` can terminate while counting relations before closure DFS. That early-stop case gets a second unchanged native call with all relation-exclusion flags1; those flags do not affect closure counts. Both card thresholds must agree independently. The initial partial score output is preserved in generated/pilot_scores.jsonl and not used in any aggregate. Resume writes completed score files; it reuses existing packets only for an interrupted scoring replay, never replaces a packet. The original failed invocation precedes this adapter in CLOCK. OPERATIONS_ADDENDUM pins the adapter before completed rescoring.

Fresh pilot namespace95010000 is32balanced EN/FI per12laws; main95100000 is128per selectedC3,BR,AT,LC,CH8,RG. Always use frozen priority and pilots; no survivor reranking. Main and pilot are separate. Five survivors remain CUT; no main score is imputed. Full card and S2 use identical packets. Scope8 closure counter is unchanged; native ABOVE gives a lower bound, not an exact count above its cutoff.

StageC uses a separate pre-plant solver protocol/hash. The two selected methods use a STRONG CHOSEN RESET-CRIB oracle and uniform tiny letters, N11/13/17,A5/6/7,m2/3/3. Only terminal ciphertext is visible to learners. All learned functions are sealed before planted-key validation. The trueS is used only by the evaluator for model-membership certification in learned coordinates. Do not mistake this for common-S inference or a comparable step84 speedup. The fixed Hankel budget retains rank failures.

StageD is SKIPPED with zero Eye reads. No target CLI, cached Eye array, scratch/private fixture, or other pending file is needed. No shared ledger/map build is permitted for this lane. Required artifact-budget command after staging owned files: `/Users/vycdev/eyeloop/venv/bin/python -B scripts/check_artifact_budget.py`.

Compare deterministic packet and learned-key hashes in GENERATED_MANIFEST; timing logs/native binary hashes can differ across builds. Full native audit rows live in ignored generated, with compact committed summaries. All outputs/cache/temp/bulk stay task-local. At most one controller and one awaited single-thread worker, never a detached helper.
'''
    (M.OUT/'REPRODUCE.md').write_text(text)

if __name__=='__main__':
    {'receipts':build_receipts,'report':report,'pending':pending,'reproduce':reproduce}[sys.argv[1]]()
