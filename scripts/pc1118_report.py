"""Human-readable PASSCORE report from sealed receipts; no puzzle input access."""
from pc1118_common import *

NEXT='Derive and test a LETTER_TICK invariant from repeated ciphertext labels and reset clocks, without source-copy assumptions.'

def render():
 p=read(R/'PILOT1118.json');cal=read(R/'CALIBRATION1118.json');rule=read(R/'CORERULE1118.json');ctrl=read(R/'CONTROLS1118.json');v=read(R/'VALIDATION1118.json');bc=read(R/'BUILDER1118_calibration.json');bp=read(R/'BUILDER1118_pilot.json');res=read(R/'RESERVATIONS1118.json');tim=read(R/'TIMING1118.json')
 clocks=[json.loads(line)for line in(R/'CLOCK1118.jsonl').read_text().splitlines()]
 start=next(datetime.datetime.fromisoformat(x['utc'])for x in clocks if x['stage']=='stage3_calls_before');end=next(datetime.datetime.fromisoformat(x['utc'])for x in clocks if x['stage']=='stage3_outputs_sealed');batch=(end-start).total_seconds();throughput=1705*batch/168
 readable='No readable unknown-solver text appeared.'if not v['readable_unknown_outputs']else f"{v['readable_unknown_outputs']} A27-readable synthetic outputs appeared; their exact text is saved in READABLE_SYNTHETIC1118.json. No Eye text was accessed."
 rows=[]
 for plant,null,a in zip(p['plants'],p['nulls'],p['anatomy']):
  rows.append(f"| {plant['case']} | {a['detected']} | {a['core_satisfied']}/{a['required']} | {'yes'if a['true_key_retained']else'no'} | {plant['key_count']} | {null['key_count']} | {'yes'if plant['counts_exact']and null['counts_exact']else'no'} |")
 s=f'''# PASSCORE — step 1118, lane 2

**{p['status']}.** {readable} No Eye packet was opened or hashed, no Eye census or owner gate ran, and all **341 LETTER_TICK members remain unresolved**. This fourth LETTER_TICK step walls under the frozen recovery method. It does not exclude the cipher family.

Start: **2026-11-06T09:32:40Z**. Hard limit: **12,600 measured awake seconds**. UTC elapsed is charged conservatively on the nonsleeping Mac. CLOCK1118 records checks before every stage and all checkpoints. Numerical jobs use at most two processes with one solver/library worker each. Every stage was committed and pushed; shared ledgers, README, AGENTS and the research map were not edited by this task.

## Pins and reservations

Packet metadata `92163ee3`, framing 933, the opening tree, the first-49 E1/W1 mask, the 341 retained 1105 members, PASSEQ1115, both passage detectors, the 1084 null law and the 1095 fault-premise rule are pinned in PINS1118. The retained list matches the expressly allowed read-only lane-3 catalogue. Actual packet and passage-map glyph content were not read.

SELECTOR1076 table SHA: `{TABLE_SHA}`. A27 v3 designation: `{V3_SHA}`. Their reconstruction and independent calibration checks pass. The owner gate remains 3/4 fresh plants with at least 98% correct plaintext, every residual certified ciphertext-equivalent under a legal key, exact full re-encryption, and unreadable matched nulls. Unique plaintext still requires exact recovery.

The fail-closed freshness audit covers the requested steps 1004 and 1006–1118 through **{res['audit']['observations']:,} accessible administrative observations**. It asserts the exact-path allowlist before content access. Freshness is conditional on accessible metadata; missing/excluded steps are listed in RESERVATIONS1118, including protected running 1116/1117 outputs. Three disjoint cohorts of 16 books each were reserved before prose access. Used book IDs: {res['used_ids']}. Gate books remain unread. Discovery precheck corrections are documented in CORRECTIONS1118.

## BUILDER1118

**{bc['qualified']}/8 calibration plants and {bp['qualified']}/4 pilot plants pass the framing checks:** the nine body lengths, no adjacent doubles, all 36 opening forks, and the exact declared first-49 mask. Each begins with a natural prose root copied through the opening tree, then fresh prose continuations. W1 quotes two four-letter words from the same book with matching activity counts. Six bodies quote an unedited, naturally recurring 30-character prose fragment. Every source interval, quote, join and construction rejection is recorded. No random letters are inserted into these cohorts. The joined bodies are explicitly composite prose, rather than continuous original book windows.

Calibration detected-span counts: **{[c['qualification']['detected_spans']for c in bc['cases']]}**. Their length ranges are {[c['qualification']['detected_length_range']for c in bc['cases']]}. Pilot counts: **{[c['qualification']['detected_spans']for c in bp['cases']]}**, with ranges {[c['qualification']['detected_length_range']for c in bp['cases']]}. The Eye comparator is **18 spans, lengths 25–34**. Qualification tests framing; it does not invent a span-count threshold or claim these distributions match. The zero-span calibration case remains included. BUILDER1118 is reusable with these disclosed source and qualification limits; it alone supplies no gate credit.

## Frozen rule and controls

For a detected span of length n, CORERULE1118 chooses an optional core of length `max(24,n-8)`, trimming at most four characters from each end. A core permits **one differing source letter**. At least **55% of distinct detected spans**, rounded up and always at least one, must satisfy a core. Optional equalities preserve the complete physical clocks and both position-49 charts. A differing letter may alter later activity; no constant clock offset is imposed across that break.

The calibration-only floor grid chooses the largest fraction with maximum planted-key retention: **7/8 keys retained**. Allowed cores hold on **122/139** spans, compared with **18/139** full exact copies. Requiring every core retains only **2/8** keys. Supplied-key checks independently certify the seven retained plant witnesses; these are diagnostics, not recovery credit. A packet with zero detected spans cannot meet the nontrivial floor.

SOUNDNESS1118 was written before controls. **12/12 reduced packets** match independent exhaustive naming and source-word enumeration: **60,480 namings and 3,072 source words**. **4/4 supplied-key packets**, totaling **4,108 characters**, decrypt exactly. **4/4 proven faults return EMPTY**, including two altered internal source letters in a sole required one-break core. Each fault premise was saved before its call. The all-cores-imposed mutant reproduces **168/168 historical 1115 counts**, all zero. These are conditional copy-premise counts, not unrestricted family exclusions.

The baseline calibration search runs **252 calls** on eight plants and four strict nulls, each under the true member and 20 others, at six seconds per call. Results: **{cal['status_counts']}**, with **zero unknown-key witnesses**. The 21 exact EMPTY calls concern the zero-span plant; the other 231 calls are unresolved. Counts project observed glyph namings, with canonical unused-slot completion. Capped counts are lower bounds.

Baseline calls exhausted their budget before branching. Sixteen additional training-only probes compare presolve disabled with one presolve iteration at 20 seconds per call. They find zero keys in either mode, with **246,730 versus 773,379 branches**. The one-iteration mode is frozen for the pilot. All 12 exhaustive, four supplied-key and four fault controls pass again under that setting. The unchanged historical mutant keeps its verified counts. The 20-second pilot cap replaces the earlier planning placeholder before fresh pilot generation; the timing choice and configured controls were pushed first.

## Sealed pilot, anatomy and price

Four fresh plants use seeds 1118200000–3, with strict null seeds 1118250000–3. The inputs, rule, solver configuration, 20-second cap, 256-key count cap, two-worker limit and selector were pushed before calls. Every plant and null is tested under its true member plus 20 alternatives: **168 calls**. Workers read ciphertext, tested member and rule; evaluator answers reside in separate files in the same clone. This is procedural separation, without a claim of answer-isolated blinding. All outputs were sealed and pushed before answer grading.

| Case | Detected spans | True cores / required | Planted key retained | Plant keys found across 21 | Null keys found across 21 | Complete counts |
|---|---:|---:|---|---:|---:|---|
{chr(10).join(rows)}

All **168 calls are UNKNOWN_TIME**. No key or plaintext candidate is selected: **0/4 recovery success**. Nulls earn **0/4 success**, because unresolved zero-witness calls are not certified empty or unreadable. The true-key retention rung transfers to only **2/4 fresh plants**: the failures have 0/1 and 9/11 required cores. Post-seal supplied-key diagnostics confirm these results without changing the unknown-search grade. No tested rule establishes plant/null separation; unresolved nulls cannot support a universal claim about possible core rules.

**POWERED=False; PRICED=False.** Mean/max model-build-and-search wall times are **{p['mean_seconds']:.3f}/{p['max_seconds']:.3f} seconds**. Primary-only 1,705-call arithmetic at two workers gives **{p['forecast_mean_seconds_2workers_1705calls']/60:.2f}/{p['forecast_seconds_2workers_1705calls']/60:.2f} minutes**, against 75 minutes. Measured batch throughput, including dispatch, detector and serialization overhead, gives **{throughput/60:.2f} minutes**. All calls were capped, so these figures do not price a completed census. The conservative certificate-work arithmetic is **{p['full_certificate_forecast_seconds']/3600:.2f} hours**, assuming 38 call equivalents per member/packet: primary count, 18 deletions, 18 leave-one-out checks and one independent verification. Additional null hits could add work. No powered queue request is issued.

Stage 4 is **NOT RUN**: no FREEZE1118, Eye read/hash, census, Eye-parent null, OPEN/DEAD result, conflicting core set or leave-one-out death. Stage 5 is **NOT RUN**: no fresh owner-gate cases or Eye decode. All 341 members remain unresolved and the owner gate is unchanged. No cipher SIGNAL or Tier 2 promotion is claimed.

## Replay and delivery

Independent literal replay verifies **{v['literal_characters']:,} characters** and every reported full-size key. All **12 plant seeds and eight null seeds replay exactly**. Independent scalar checks confirm lengths, histograms, opening forks, the first-49 mask, locked spans and borders, no doubles, changed global equality pattern, and at least 30 changed cells. The **420 primary calls, 16 training probes and 168 historical mutant counts** recount. GENERATED_MANIFEST1118 records bulk hashes, sizes, dependencies, seeds and regeneration commands; the live closeout log is explicitly excluded.

CORRECTIONS1118 records the fail-closed discovery corrections, missing NumPy import before mutant calls, OR-Tools API adjustment, JSON tuple/list replay comparison, three early owned bytecode caches moved under generated storage, and denied own-process nice wrapper. No numerical control disagreement occurred. All writes remained inside this repository, with bulk/temp/cache storage under generated after that correction. No private fixture, historical answer, protected running output, long-job copy, queue output, game/save/Steam/login, contact, external research post, global install, other-process intervention, system/power setting or event log was accessed. No helper process remains. Artifact budget and staged whitespace checks pass before each checkpoint.

NEXT: {NEXT}
'''
 (ROOT/'notes/PASSCORE_20261106.md').write_text(s)
 pending=f'''# Step 1118 lane 2 handoff

PASSCORE built eight calibration plants and four pilot plants matching all 36 Eye opening forks and the first-49 mask, with every prose fragment and join recorded. Its frozen optional-core rule retained 7/8 training keys but only 2/4 fresh planted keys, and the pilot ended PASSCORE_WALL with no Eye input, gate or decode run.

| Tier | Idea | Expected observation / test | Result | Numerical receipt |
|---|---|---|---|---|
| 1 | BUILDER1118 reusable gate-cohort builder with disclosed prose joins | Ciphertext-only lengths, no doubles, 36 forks, first-49 mask; report detector ranges separately | UNCLEAR: framing works; source and span distributions remain conditional | 8/8 calibration, 4/4 pilot pass framing; pilot spans 15,1,20,18 versus Eye 18; complete source/join receipts |
| 1 | PASSCORE optional passage cores for 341 LETTER_TICK members | Trim at most 4 each end, minimum 24, one differing letter, 55% floor; exact CP and SELECTOR1076; fresh four-plant/four-null pilot | UNCLEAR / PASSCORE_WALL; no family exclusion or gate credit | True-key retention 7/8 calibration, 2/4 pilot; 12 exhaustive + 4 supplied + 4 fault controls pass; 168 historical counts reproduced; 168 fresh calls time out with zero keys; recovery 0/4, null success 0/4 |

{readable} Zero Eye reads, calls or deaths; 341 unresolved members. Primary throughput arithmetic is {throughput/60:.2f} minutes at two workers, exceeding 75 minutes; capped calls prevent completion pricing. All 12 plant/eight null seeds and {v['literal_characters']:,} literal characters replay.

Report: notes/PASSCORE_20261106.md; receipts: results/passcore_1118_20261106/; bulk: generated/pc1118/.

NEXT: {NEXT}
'''
 (ROOT/'notes/pending/step1118_IDEAS_ROWS.md').write_text(pending)
 return dict(batch_seconds=batch,primary_throughput_arithmetic_seconds=throughput,completion_price_valid=False)
