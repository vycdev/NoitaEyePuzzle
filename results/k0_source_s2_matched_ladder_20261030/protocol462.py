"""Freeze only before development calibration and fresh pilot."""
import ladder as L
B=L.B;O=L.OUT
assert not (O/'FREEZE.json').exists()
B.clock('Stage0 before freeze')
protocol=dict(task=462,arms=L.ARMS,dosed=L.DOSED,new_arm=None,
 dose_rule='For each group/arm, generate the exact step398 endpoint from the pinned source398 RNG. Construct a plaintext-only deterministic exact-bag permutation path from NAT: one simultaneous prefix/fork-and-donor bundle, followed by randomly interleaved within-body suffix swaps that fix target positions. Apply floor(d*M) of M bundles, all at d=1. Thus intervention exposure is nested and monotone, not a guarantee of monotone S2 or E8. Prefix bundle can create a discontinuity. d0 and d1 are exact endpoints; all intermediate histograms, lengths and 36 prefix relationships are exact.',
 reference='No new transfer-formula arm. Retain only the eight requested398 arms.',
 calibration=dict(trials=B.balanced(462001000,8),levels='0,1, then four adaptive midpoints of[0,1]; if observed S2>67 move lower bracket to dose, otherwise upper bracket to dose',reuse='same4EN+4FI development groups at all doses',selection='closest observed S2 median to67 within inclusive[55,80], ties smaller dose; E8 never enters selection',unreachable='drop dose arms without observed in-band setting; REFRAIN measured once at its fixed398 dose1 and retained iff development S2 in band; if none retained NO_S2_MATCH'),
 pilot=dict(trials=B.balanced(462010000,8),NAT_window=[.33,.60],full_plant='paired full-dose398PLANT vsNAT: median E8 shift <=-.10 and stratified whole-group bootstrap95 mean shift upper<0',measurement='serialized artificial lag-count shift of exactly-.10',S2_window=[50,85],power='4000 stratified empirical bootstrap samples of16EN+16FI from pilot4+4; half-width=(upper-lower)/2. If every matched arm above.07: PILOT_STOP. Any control failure FAILED_CONTROL. No outcome pruning.'),
 main=dict(trials=B.balanced(462100000,32),verdict_order=['FAILED_CONTROL','NULL_REACHES','NO_SOURCE_ESCAPE','SOURCE_ESCAPE','SOURCE_PARTIAL'],
 failed='any physical, no-double, null-invariant, seed-replay, score, serialized validation or pilot-control failure',
 best_arm='largest observed group corner count, then lowest E8 median, then smallest abs(S2median-67), then alphabetic',
 corner='per-group E8<=.227 and55<=S2<=80 and all six floors true; count originals and own nulls identically',
 null_reaches='best-arm null corner count >= original count; literal0>=0 also kills the claim',
 no_escape='all matched-arm bootstrap central95 median E8 lower endpoints>.227',
 escape='some matched-arm E8 median<=.227, S2 median in[55,80], joint six-floor count>=10of32',
 partial='otherwise',
 Holm='exact one-sided sign/binomial tests against median E8=.227, both above and below for every matched arm; Holm across the full2m family. Report separately from explicitly specified median/CI verdict rules; do not silently add a significance condition toSOURCE_ESCAPE.'),
 uncertainty='4000 whole-group language-stratified percentile bootstrap replicates for E8/S2 medians; nearest-rank95 endpoints. Joint-floor fractions: exact Clopper-Pearson95, groups as units. No pair/label pseudo-replication.',
 floors=B.FLOORS,closure='cap70, UNKNOWN never passes',null='398 own isomorph-block-preserving null, new block-null462 namespace including dose; feasibility conditioned2048 proposals, no uniformity/mixing claim',
 descriptive='full measured development dose curves, fixed REFRAIN, NAT, against419 saved pilot frontier (cross-cohort descriptive only). First-return risk hazards pooled at1-4 and5-8, H=h5-8/h1-4; supplied Eye references .0286/.0403 only.',
 safety='synthetic/public sources only, no Eye array/hash/fit, no recovery gate, one worker, all new writes task-owned. Main-clone public data roots read-only.',
 rehearsal=B.read(O/'REHEARSAL.json'),dose_checks=dict(status=B.read(O/'DOSE_CONTROLS.json')['status'],count=B.read(O/'DOSE_CONTROLS.json')['checked']),
 prep_repairs=[],initial_environment_note='python alias absent, used explicit owner venv Python3.12; no scientific draw or change resulted')
B.save(O/'PROTOCOL.json',protocol)
files=sorted(list(O.glob('*.py'))+list(O.glob('*.cjs'))+[O/'INPUTS.json',O/'PROTOCOL.json'])
B.save(O/'FREEZE.json',dict(utc=B.dt.datetime.now(B.dt.timezone.utc).isoformat(),before_calibration_and_pilot=True,pins=[B.pin(p) for p in files],inherited_endpoint='source398 surrogate function text unchanged; task-specific dosed path wrapped outside it'))
B.clock('Stage0 freeze checkpoint')
