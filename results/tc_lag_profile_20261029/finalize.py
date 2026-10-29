"""Step140 closeout only; never generates or selects further research packets."""
from common import *
import shape
from run import verify, check_commitment, ARMS

clock('Stage6 before closeout and provenance')
verify();check_commitment()
old=ROOT/'results/tc_late_onset_20261029'
paths=[ROOT/'AGENTS.md',ROOT/'notes/TC_LATE_ONSET_20261029.md',ROOT/'notes/MARATHON11_20261029.md',ROOT/'notes/RETURN_ONSET_20261029.md',ROOT/'notes/IDEAS.md',ROOT/'data/research-map.json',ROOT/'scripts/check_artifact_budget.py',ROOT/'scripts/marathon8b_card_20261029.py',ROOT/'results/marathon8b_20261029/FINGERPRINT_CARD_V2.json',old/'protocol.json',old/'GENERATED_MANIFEST.json',old/'common.py',old/'run.py',old/'onset.py',old/'independent.py']
for name in ['pilot_packets.jsonl.IO.json','validation_replay_packets.jsonl.IO.json']:
 paths.extend(Path(p) for p in json.loads((GEN/name).read_text())['files'])
paths.extend(Path(p['path']) for p in read('IMPLEMENTATION_COMMITMENT.json')['files'])
paths=sorted(set(p.resolve() for p in paths))
receipts=[pin(p) for p in paths]
prior=json.loads((old/'protocol.json').read_text());prior_pins={x['path']:x for x in prior['pins']}
historical=[]
for x in receipts:
 if x['path'] in prior_pins:
  assert x==prior_pins[x['path']],x['path'];historical.append(x['path'])
save('PROVENANCE.json',dict(reads=receipts,prior_frozen_pins_matched=historical,raw_eye_reads=0,step122_reads=0,other_clone_writes=0,downloads=0,installs=0,
 process_note='One active compute worker/thread, waiting controller. nice -n10 attempted but sandbox denied setpriority; workers completed normally at inherited priority. No escalation or other-process intervention.',
 environment=dict(python=sys.version,thread_limits={k:os.environ.get(k) for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']})))
save('GENERATED_MANIFEST.json',dict(files=[pin(p) for p in sorted(GEN.rglob('*')) if p.is_file()]))
saved=read('SAVED_CHECKS.json');pilot=read('PILOT.json');confirm=read('CONFIRM.json');valid=read('VALIDATION.json');prot=read('protocol.json')
fmt=lambda x:f'{x:.6g}' if x is not None else 'undefined'
def counts(z):return f"{z['corner']}/{z['triple']}/{z['onset_corner']}/{z['onset_shape']}"
lines=['# TC plus block edits: lag profile — October 29, 2026','',
 '**Frozen reading: SHAPE OBSTRUCTION — no knob moves the shape in the binding six-arm pilot. No readable Eye plaintext appeared.** All six source arms retain the structure card, but none improves the frozen shape statistic over saved TB3 at p<.01. Screens and confirmations are **NOT RUN**, as required by the stop rule. This is a bounded source-prior result, not a cipher-family exclusion, recovery-gate result, cipher SIGNAL or Tier2 promotion.','',
 f"Owner/orchestrator step140, lane2, Tier1. Start **{START.isoformat()}**; cap12,600 measured-awake seconds. UTC elapsed is charged conservatively on the owner-described non-sleeping Mac. Protocol frozen **{prot['frozen_utc']}**, SHA-256 `{(OUT/'protocol.sha256').read_text().strip()}` before saved-score evaluation or new draws. [CLOCK.jsonl](../results/tc_lag_profile_20261029/CLOCK.jsonl) records before-stage checks and after-stage checkpoints. No step122 output was read.",'',
 '## Frozen shape item','',
 'For each of the36 body pairs, find the first same-clock mismatch d; exclude d, then count equal ciphertext labels at d+k for k=1..64. Sum counts and valid opportunities into bins1–4/5–8/9–16/17–32/33–64. The first four bins alone define the primary statistic. Every admitted packet has144/144/288/576/1,152 opportunities.','',
 'The published Eye counts are4/11/17/34/17; rates are .0277778/.0763889/.0590278/.0590278/.0147569. The early-to-plateau ratio is **R_early=14/31=.4516129032**; the late-to-near plateau ratio is **R_flat=51/56=.9107142857**. These ratios are descriptive diagnostics, not additional pilot tests.','',
 'Exactly one primary statistic is frozen: **D66=132 Σ pᵢ log(pᵢ/qᵢ)**, where pᵢ is each first-four-bin share of the packet’s returns, and qᵢ is proportional to opportunityᵢ×(14/31,1,1,1). Thus the template has the Eye’s early deficit and a flat5–32 rate; the overall rate is profiled out. Scaling every profile to66 returns prevents low-return packets from automatically looking compatible. Zero-return packets receive1,000,000 and fail. The fixed Eye region is **D66≤7.8147279033**. This chi-square3 reference cutoff is a predeclared geometric tolerance, **not a calibrated95% probability** for dependent pairs or normalized fractional counts.','',
 f"The Eye’s **D66={shape.EYE['shape']:.12f}** is positive because its three plateau bins are slightly unequal. Hand template counts14/31/62/124 give D66=0; the Eye’s hand calculation is2[11log(77/62)+51log(119/124)]. [HAND_FIXTURE.json](../results/tc_lag_profile_20261029/HAND_FIXTURE.json) and [shape.py](../results/tc_lag_profile_20261029/shape.py) specify both cases and the per-packet calculation.",'',
 '## Complete saved-packet checks, sealed before Stage2','',
 f"**PASS:544/544 packets**, all TB3/TB6 confirmations256 each and the entire T0 pilot32. The four complete saved packet/score files authenticate against step121’s committed bulk manifest. All64 lag counts/opportunities, S2, E8, P8, median onset, return-pair count and every card scalar/structure/status/hit field agree. An independently written vectorized lag counter and expected-count deviance agree to maximum error **{saved['max_error']:.3g}**. The full saved shape scores and receipt were hashed in STAGE1_SEAL.json before Stage2’s implementation commitment and first draw.",'',
 '| Saved cohort | n | D66 median [central95] | Eye lower add-one rank | Shape-region hits | Corner/triple/onset/onset+shape |',
 '| --- | ---: | --- | ---: | ---: | --- |']
for a in ['TB3','TB6','T0']:
 z=saved['cells'][a];d=z['shape'];lines.append(f"| {a} | {z['n']} | {fmt(d['median'])} [{fmt(d['central95'][0])}, {fmt(d['central95'][1])}] | {fmt(d['eye_lower_addone'])} (0/{z['n']}≤Eye) | {z['shape_hits']} | {counts(z)} |")
lines += ['', 'Rank convention is(1+#D66≤Eye D66)/(n+1), inclusive. The Eye is below the minimum of all three cohorts. TB3 and TB6 have4 and3 onset+shape packets respectively, below the requested5/256 lead threshold. Their ordinary onset-corner lead does not establish a shape lead.','',
 '## Binding pilot: source knobs and results','',
 'All arms preserve unmodified **TC-m16-L3,c=.015673386**, the nine pinned books, opening tree,1,027-character framing, source armA and key law. Source RNG is SHA256([140000000,"source",arm,trial]) first32LE into historical Mulberry32; key salt109 remains unchanged. The32 trial IDs per arm are paired across all arms,16EN/16FI, namespace140020000. Later descendant edits overwrite ancestors; baseline substitutions/motif events are not reinserted. Whole plans are conditioned only on the exact opening tree; the universally inactive TC guard proves zero ciphertext doubles.','']
for a in ARMS:lines.append(f"- **{a}:** {prot['arms'][a]} {prot['rationale'][a]}")
lines += ['', 'Each arm must have one-sided asymptotic tie/continuity-corrected Mann–Whitney D66<TB3 p<.01 against the authenticated fixed TB3 n256, and at least4/32 hits for each of the six structure items, with zero doubles. These are the frozen individual pilot p-values; no menu-adjusted significance claim is made.','',
 '| Arm | D66 median | U | p toward Eye | Corner/triple/onset/onset+shape | Shape hits | Structure pass |',
 '| --- | ---: | ---: | ---: | --- | ---: | --- |']
for a in ARMS:
 z=pilot['cells'][a];t=pilot['tests'][a];lines.append(f"| {a} | {fmt(z['shape']['median'])} | {fmt(t['U'])} | {t['p']:.12g} | {counts(z)} | {z['shape_hits']}/32 | {z['structure_pass']} |")
lines += ['', '**0/6 arms advance.** P12’s isolated1/32 onset+shape packet is retained in the record and earns no promotion. The binding rule stops generation after192 pilot packets. **Screen128 and fresh confirmation256: NOT RUN for every arm; their counts, JOINT and language results are unavailable, not zero.** No fresh confirmation evidence exists.','',
 'Structure order below: passages≥18, extras≥13, max offsets≥4, closures≥69, noncommuting≥119, triangle agreements≥25 with zero failures. UNKNOWN closures do not count as hits.','',
 '| Arm | Six structure hit counts /32 | All-six same-packet hits | Plans / opening rejects | Reject rate | Pilot cardv2+S2 JOINT |',
 '| --- | --- | ---: | --- | ---: | --- |']
for a in ARMS:
 z=pilot['cells'][a];hits='/'.join(str(v['hits'][0]) for v in z['card']['structure'].values());lines.append(f"| {a} | {hits} | {z['card']['joint'][0]} | {z['attempts']} / {z['rejections']['opening_tree']} | {100*z['conditioning_reject_rate']:.3f}% | {z['JOINT']} |")
lines += ['', 'Opening rejection varies from0% to78.378%; these are accepted, opening-conditioned populations. Long/delayed ancestor edits can overwrite later fork distinctions. Conditioning is not a fit to any score and is not a universal unconditioned source law. P12 skips motif positions; its effective edited length can be less than12. All realized edit plans, changed-position counts and masks remain in the generated packet receipts.','',
 '## What the source knobs changed','',
 'The empirical result does not identify a knob that produces the target profile. Smaller blocks and delayed edits mainly enlarge the unwanted short-lag spike. P12 lowers early returns relative to TB3, but also lowers the plateau; all six pooled profiles still fall from5–16 to17–32. These pooled diagnostics do not replace the per-packet binding test.','',
 '| Cohort | Rate1–4 | Rate5–8 | Rate9–16 | Rate17–32 | Rate33–64 | Pooled R_early | Pooled R_flat |',
 '| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |',
 '| Eye | .027778 | .076389 | .059028 | .059028 | .014757 | .451613 | .910714 |']
for a,z in [(a,saved['cells'][a]) for a in ['TB3','TB6']]+list(pilot['cells'].items()):
 sh=shape.calculate(z['bins'],z['bin_opportunities']);lines.append(f"| {a} | "+' | '.join(f'{x:.6f}' for x in z['bin_rates'])+f" | {fmt(sh['R_early'])} | {fmt(sh['R_flat'])} |")
lines += ['', 'The predeclared shape obstruction is limited to these six source interventions at32 packets each. A nonsignificant pilot does not prove that small effects are absent, and noTC-family exclusion follows. The source duration/timing choices affect the early spike, but **none tests positively as the controller of a flat5–32 plateau**.','',
 '| Pilot arm | EN S2 median [95%]; Eye66 inside | FI S2 median [95%]; Eye66 inside | b / S2 / C6 containment |',
 '| --- | --- | --- | --- |']
for a in ARMS:
 z=pilot['cells'][a];parts=[]
 for l in ['en','fi']:
  s=z['per_language'][l]['S2'];parts.append(f"{fmt(s['median'])} [{fmt(s['central95'][0])}, {fmt(s['central95'][1])}]; {s['inside']}")
 lines.append(f"| {a} | {' | '.join(parts)} | {z['b']['inside']} / {z['S2']['inside']} / {z['C6']['inside']} |")
lines += ['', 'These small pilot strata use inverse empirical ranks1/16; they are diagnostic. Full six-scalar intervals, all per-language fields and conditioning counts are in PILOT.json. The existing card constants are reused unchanged; the only new Eye inputs for the lag item are the quoted bin counts/opportunities. No Eye arrays were accessed.','',
 '## Validation, artifacts and delivery','',
 f"**PASS:192 new supplied-key packets /197,184 characters**, all lengths/ranges/opening relations, zero doubles and zero guard firings. Independent physical scatter decoding and scalar/lag/shape checks cover24 packets,4 per arm; maximum scalar/shape discrepancy **{valid['max_error']:.3g}**. Sixteen complete packets seed-replay exactly, including key/source/ciphertext, edits, attempts and rejection counts. No unknown-key search or readability scoring was performed.",'',
 'A waiting Python controller invokes one single-thread Node worker; numerical/UV/V8 pools are limited to1. **Priority limitation:** nice -n10 was attempted, but the workspace sandbox returned “setpriority: Operation not permitted”; the workers completed at inherited priority. There was no escalation, settings change, process inspection or intervention in another process. All task/temp/cache/bulk writes are repository-local; other-clone accesses are read-only pinned public corpora and the historical C6 implementation. No installation or download occurred.','',
 'PROVENANCE.json records exact read paths and historical-pin checks. GENERATED_MANIFEST.json seals ignored jobs/packets/scores/logs; REPRODUCE.md supplies commands and dependencies. Step121’s files, historical protocols and the owner98%-plus-proven-equivalence gate remain unchanged. Lane1 owns IDEAS/map/README/AGENTS; only this task’s pending handoff is written. No research-map build was run. CHECKS.json records staged artifact-budget validation.','',
 'NEXT: Test whether resampling the post-fork substitution rate, with TC and block-edit timing fixed, changes the conditional5–32 return-hazard slope on fresh synthetic packets.']
(ROOT/'notes/TC_LAG_PROFILE_20261029.md').write_text('\n'.join(lines)+'\n')
handoff=['# Step140 — TC lag-profile source-knob pilot','',
 'Six source-knob arms retained the structure card but none significantly improved the frozen early-deficit/flat-plateau shape over TB3, so the binding pilot stopped before screening or confirmation. No readable Eye text appeared; the frozen reading is SHAPE OBSTRUCTION for this finite source menu, with no model exclusion or recovery-gate credit.','',
 '| Hypothesis | Expected observation | Test | Tier1 result and numerical evidence |',
 '| --- | --- | --- | --- |',
 '| Step121 onset-corner compatibility also supplies the Eye lag shape. | Saved onset corners overlap a predeclared shape region. | Complete authenticated TB3/TB6 confirmations256 each plus T0 pilot32; single D66 statistic, independent recount and card replay. | NOTHING for requested shape lead: Eye D66=.568639, lower rank1/257 in both TB3/TB6; onset+shape4/256 and3/256. All544 checks pass. |']
for a in ARMS:
 z=pilot['cells'][a];t=pilot['tests'][a]
 handoff.append(f"| {a}: {prot['arms'][a]} | Lower D66 toward Eye with structure retained. | Namespace140000000,32 balanced packets vs savedTB3n256; MWp<.01 and each structure item>=4/32. | NOTHING: p={t['p']:.12g}; D66median={fmt(z['shape']['median'])}; corner/triple/onset/onset+shape={counts(z)}; structurePASS. |")
handoff += ['| Source/codec/scorer implementation is reproducible. | All independent controls agree. | Physical scatter/lag/scalar/shape checks24 packets;16 full seed replays; complete structural checks192. | PASS:197,184 roundtrip characters,0 doubles,0 guards,max error9.95e-13. |','',
 '[Report](../TC_LAG_PROFILE_20261029.md); [compact receipts](../../results/tc_lag_profile_20261029/). Screens/confirmations NOT_RUN by binding stop. NEXT: resample post-fork substitution rate with TC/block timing fixed, testing the conditional5–32 hazard slope on fresh synthetic packets.']
(ROOT/'notes/pending/step140_IDEAS_ROWS.md').write_text('\n'.join(handoff)+'\n')
clock('Stage6 report provenance and handoff checkpoint')
