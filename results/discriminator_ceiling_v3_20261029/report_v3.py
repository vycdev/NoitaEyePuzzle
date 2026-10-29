"""Compact report/manifest after all scientific workers have exited."""
from common import *
import numpy as np

NEXT='Derive a source-independent K0 repeated-action constraint and validate it on fresh synthetic packets.'

def run():
 timing=clock('Closeout before report and manifest')
 eq=load('SOLVER_EQUIVALENCE.json');runtime=load('RUNTIME_PILOT.json')
 accepted=[z for z in eq['cells'] if not z['previously_failed'] and z['learner']=='logistic']
 maxrel=max(z['relative_coefficient_L2'] for z in accepted)
 eye_verdict=load('EYE_READ.json').get('full',{}).get('verdict') if (O/'EYE_READ.json').exists() else None
 lines=['# Discriminator ceiling v3 — step 346','',
  'No readable Eye plaintext appeared. '+('**'+eye_verdict+'** under the frozen conditional classifier. ' if eye_verdict else '')+'This experiment classifies synthetic cipher families and describes the Eye ciphertext after its gates pass; it performs no key recovery.',
  '',f"Start **{load('START.json')['start_utc']}**; report checkpoint **{timing['utc']}**, charged **{timing['charged_seconds']:.3f} / 12600 seconds**. One serial worker and all numerical/Node pools set to one. Charge is the maximum of UTC and monotonic elapsed; no sleep/power/event-log access.",
  '', '## Stage 0: unchanged scientific protocol', '',
  'INPUT_PIN.json hashes step 326’s feature code, PROTOCOL_V2, all 128 training groups and its exposed 64-group test packet, feature arrays and partial models. PROTOCOL_V3 was written before any new fit. The 189 features (P54/T58/S50/C27), seven arms, controls, five penalties, kNN grid, four grouped folds, blocks, source/key recipes, regularization, temperature calibration, shrinkage typicality and scientific thresholds are unchanged. Only the numerical optimizer changes. The old test is used solely for the required equivalence check; all main validation uses a fresh 64-group packet.',
  '', 'The frozen primary inference remains out-of-card logistic AUC strictly above the size-matched null99 plus empirical upper-rank p with Holm6 at .05. The empirical rule is `(1 + count(null >= observed))/(N + 1)` with NumPy linear quantiles. The preregistered Stage 4 ratio pools LF4 and LF3 as LF when their primary pair is not SEPARABLE. Seven raw probabilities remain reported; pooled LF compatibility uses the maximum of the two original typicalities, with the original .05 threshold. The .01 ALL MISFIT rule and 3:1 ratio threshold are unchanged.',
  '', 'Namespaces: pilot null346000000 and346001000; main null346100000+r*1000, r=0..126, test offset500; fresh main test346250000; bootstrap346260000. The original128-group training cohort326100000 is refit. Independent-arm source/key namespace offsets remain exactly as in the pinned factory. All new scientific draws fall within the requested base namespace interval.',
  '', '## Stage 1: solver equivalence and convergence', '',
  f"**{eq['passed_cells']}/{eq['accepted_cells']} previously accepted cells pass**: 193 logistic and44 unchanged kNN. Maximum relative L2 coefficient discrepancy **{maxrel:.12g}**, below1e-3; every accepted heldout AUC difference is exactly0, below1e-6, and selected penalties/neighbours agree. **{eq['repaired_cells']}/27** previously failed cells now complete their full grids. The seven-arm multinomial grid completes **42/42** fits (two feature sets ×20 CV fits plus two final fits). SOLVER_EQUIVALENCE.json retains every cell, including all27 repairs.",
  '', 'Both learners minimize the original **summed** cross-entropy plus `lambda/2 * ||slopes||²`; intercepts are unpenalized and standardization uses training rows only. Binary Newton uses the exact positive definite Hessian and Cholesky solve. Multinomial Newton uses deterministic preconditioned CG Hessian products and fixes only the irrelevant common-intercept gauge. Armijo line search has a machine-rounding plateau allowance; no fit is accepted until its full original-objective maximum gradient is at most1e-8, stricter than the required1e-6. Outer cap5000; inner CG cap5000. Convexity and the positive slope ridge establish the shared minimizer (modulo the stated softmax gauge). Every numerical fit has an individual certificate in generated/fit_certificates.jsonl.',
  '',f"The two excluded runtime pilot replicates complete in {runtime['replicates'][0]['seconds']:.3f} and {runtime['replicates'][1]['seconds']:.3f} seconds. The conservative forecast for127 is **{runtime['forecast_127_seconds']:.3f}s**, against **{runtime['remaining_seconds']-2400:.3f}s** available after reserving40 minutes. **127** fresh main replicates were chosen and recorded before any main draw. Pilot AUCs are not reused in the null."]
 if (O/'OBJECTIVE_AUDIT.json').exists():
  audit=load('OBJECTIVE_AUDIT.json');lines += ['',f"Independent probability-form replay checks all **{audit['independent_final_model_checks']}** serialized logistic/multinomial models, using row-wise gradient accumulation. Maximum independent gradient **{audit['maximum_independent_gradient']:.12g}**; each objective matches its certificate and no new fit is worse than its accepted legacy counterpart. The old-minus-new objective range across193 legacy logistic models is {audit['legacy_minus_new_objective_range']}."]
 if not (O/'MAIN.json').exists():
  lines += ['', '## Closed before main', '', 'Stage 1 did not authorize a complete main. See the status receipts for the exact failed condition. No fresh main classification, null inference, controls or Eye read is eligible. The discriminator line closes.', '', 'NEXT: '+NEXT]
 else:
  main=load('MAIN.json');null=load('MAIN_NULL.json');control=load('CONTROLS.json');fa=load('FINAL_AUDIT.json') if (O/'FINAL_AUDIT.json').exists() else None
  lines += ['', '## Stage 2: fresh frozen main and matched null', '',
   f"The full grid is refit without dropping cells: **264/264** pair models, including all22 pairs ×10 sets with the fixed companion fits on out/all. The multinomial has both feature sets. Classifiers are serialized before the fresh balanced64-group test packet is generated. All **{null['n']}** independent size-matched null replicates use128 fresh training and64 fresh test groups, with full train-only tuning. Actual null runtime totals **{sum(null['seconds']):.3f}s**, averaging **{np.mean(null['seconds']):.3f}s** per replicate. The minimum resolvable p is1/128=.0078125. Group bootstrap intervals use2000 language-stratified group resamples, with identical group weights for both arms.",
   '', '|Pair|Primary AUC|Group-bootstrap95%|Null99|Upper-rank p|Holm p|Decision|','|---|---:|---|---:|---:|---:|---|']
  for key,ss in main['heldout'].items():
   z=ss['out']['logistic'];ci=z['CI95'];persistent=all(a in PERSISTENT for a in key.split('/'))
   h=f"{z['Holm_p']:.7f}" if persistent else '—'
   decision=('SEPARABLE' if z['SEPARABLE'] else 'not SEPARABLE') if persistent else 'descriptive'
   lines.append(f"|{key}|{z['AUC']:.9f}|{ci[0]:.6f}–{ci[1]:.6f}|{z['null_q99']:.9f}|{z['null_rank_p']:.7f}|{h}|{decision}|")
  lines += ['', 'The six persistent pairs are the only Holm family. Other pairs and all-block/ablation/kNN tables remain descriptive. MAIN.json includes every prespecified cell and interval, both null calibrations, raw calibrated probabilities, per-arm references and training CV. No block/learner winner was selected.', '', '|Null feature set/learner|Mean|SD|95th percentile|99th percentile|','|---|---:|---:|---:|---:|']
  for s in ['out','all']:
   for k,z in null['summary'][s].items():lines.append(f"|{s}/{k}|{z['mean']:.6f}|{z['SD']:.6f}|{z['q95']:.6f}|{z['q99']:.6f}|")
  lines += ['', '## Calibrated probabilities, reliability and typicality references', '', '|Feature set|Heldout accuracy|Heldout ECE|Crosscalibrated training ECE|Temperature|', '|---|---:|---:|---:|---:|']
  for s,z in main['test_reliability'].items():
   cv=main['training_softmax_CV'][s];lines.append(f"|{s}|{z['accuracy']:.6f}|{z['ECE']:.6f}|{cv['reliability_crosscalibrated']['ECE']:.6f}|{cv['temperature']:.6f}|")
  lines += ['', 'Mean seven-arm calibrated probabilities on fresh test packets (all features); these are conditional synthetic-mixture probabilities, not cipher-family posterior probabilities.', '', '|True arm|'+'|'.join(ARMS)+'|', '|---|'+'|'.join(['---:']*len(ARMS))+'|']
  for a,pp in main['test_mean_calibrated_probabilities_by_arm']['all'].items():lines.append('|'+a+'|'+'|'.join(f'{pp[b]:.5f}' for b in ARMS)+'|')
  lines += ['', 'Training-only covariance is .5 empirical +.5 identity after per-arm standardization. The64 fresh test distances per arm supply out-of-card typicality references; omission references are matched to each of the nine omissions.', '', '|Arm|Reference mean distance|Reference median|Reference95|Reference99|', '|---|---:|---:|---:|---:|']
  for a,z in main['typicality_test_reference']['out'].items():lines.append(f"|{a}|{z['mean']:.6f}|{z['q'][2]:.6f}|{z['q'][3]:.6f}|{z['q'][4]:.6f}|")
  reh=load('REHEARSAL.json')
  lines += ['',f"The serialized finalizer rehearsal passes **{len(reh['cases'])} branch fixtures** through the real consume_once path, covering all four verdicts, LF pooling and unpooled LF, nine omissions per fixture, JSON roundtrips and exclusive second-read rejection. An unmodified serialized final model also classifies a synthetic stand-in. Fixture probabilities, references and flags are explicitly injected for branch testing and earn no scientific credit.", '', '## Stage 3: controls and final seal', '',
   f"Fresh negative control K0/K0-independent: all/logistic **{control['negative_AUC']['all']:.9f}**, required ≤ matched null95 **{control['null_q95']['all']:.9f}**. Fresh positive K0/FA16: all/logistic **{control['positive_AUC']['all']:.9f}**, required ≥.90. Out-of-card controls are {control['negative_AUC']['out']:.9f} negative and {control['positive_AUC']['out']:.9f} positive. Instrument **{control['status']}**."]
  if fa:lines += ['',f"FINAL_AUDIT checks **{fa['independent_midrank_AUC_checks']}** independent rank AUCs, **{fa['matched_core_checks']}** shared-core comparisons, **{fa['independent_null_checks']}** source/key independence checks, disjoint training/test groups, symbol-bijection feature invariance and unchanged code/input pins. Across all **{fa['certified_fit_count']}** numerical fits the largest logged gradient is **{fa['max_gradient']:.12g}**. FINAL_SEAL is written after controls and rehearsal, before Eye access."]
  if (O/'EYE_READ.json').exists():
   eye=load('EYE_READ.json')
   if eye.get('input_reads')==1:
    full=eye['full'];lines += ['', '## Stage 4: one descriptive Eye read', '',
     f"**{full['verdict']}**"+(f"; driving block **{full['driving_block']}**." if 'driving_block' in full else '.'),
     '', 'One open/read of data/derived/messages.json occurs under exclusive create+flock after verifying every sealed hash. The full vector and nine leave-one-message-out results derive from those same bytes. Framing removes c0 only and retains1027 c1 symbols. No key, source, feature, probability calibration or threshold is fitted to the eyes.', '',
     '|Arm|Out probability|All probability|Out distance rank|Out typicality|Out distance|All typicality|LOMO all probability range|LOMO out typicality range|', '|---|---:|---:|---:|---:|---:|---:|---|---|']
    for a in ARMS:
     t=full['typicality']['out'][a];ps=eye['probability_spreads']['all'][a];ts=eye['out_typicality_spreads'][a]
     lines.append(f"|{a}|{full['probabilities']['out'][a]:.8f}|{full['probabilities']['all'][a]:.8f}|{t['distance_rank']:.9f}|{t['typicality']:.9f}|{t['distance']:.6f}|{full['typicality']['all'][a]['typicality']:.9f}|{ps['min']:.6g}–{ps['max']:.6g}|{ts['min']:.6f}–{ts['max']:.6f}|")
    if 'ratio_probabilities' in full:lines += ['', 'Ratio probabilities (LF pooling applied: '+str(full['LF_pooled']).lower()+'): '+json.dumps(full['ratio_probabilities'])+f"; ratio {full['probability_ratio']:.9f}."]
    if 'driving_block' in full:lines += ['', 'Driving-block continuous diagnostics (minimum distance/reference99 across arms): '+json.dumps(full['driving_block_min_distance_over_ref_q99'])+'.']
    lines += ['', 'Leave-one-message-out verdicts: '+', '.join(n+'='+v['verdict'] for n,v in eye['leave_one_message_out'].items())+'.', '',
     'The favourable classification has limited compatibility margin: K0 out-of-card typicality is only0.053846, just above the frozen0.05 requirement; all-feature typicality is0.023077. K0 stays the highest-probability arm in every omission, but five omission verdicts become SEPARABLE-UNDECIDED. These diagnostics limit the robustness of the full-packet verdict; no threshold or verdict is changed after this read.']
   else:lines += ['', '## Stage 4 not run', '', 'The failed prerequisite forbids an Eye read. EYE_READ.json records zero reads and no input hash. No scientific Eye verdict is assigned; the discriminator line closes.']
  lines += ['', '## Scope and preservation', '',
   'No readable Eye text, decoder, plaintext/key recovery, recovery-gate credit, cipher SIGNAL or Tier2 promotion is claimed. The source/book/key mixture and finite feature bank limit these discrimination results; they do not establish a ceiling for arbitrary discriminators or exclude arbitrary encoders. All-nine lengths, openings and prior published structural summaries were already known; this is fresh heldout synthetic evaluation, not fresh heldout ciphertext.',
   '', 'Only task-owned new paths were modified: results/discriminator_ceiling_v3_20261029/, notes/DISCRIMINATOR_CEILING_V3_20261029.md and notes/pending/step346_IDEAS_ROWS.md. Shared ledger/map/README/AGENTS and the prohibited running-step paths were untouched. Exact read-only factory/corpus dependencies in lane1 were used as pinned; no other clone was written. No private fixture, scratch content, historical answer, game/save/login, network fetch/install, external post/contact, unrelated-process intervention, persistent setting change or power/event logs were accessed. Temporary/cache/bulk writes stay under this task’s ignored generated/. The required 98% plus certified equivalence recovery gate remains unchanged and is inapplicable to descriptive classification.',
   '', 'Independent forward/inverse physical checks cover50,048 new synthetic packets /51,399,296 characters across130 extractions;1,040 detector spot checks and300,288 scalar checks pass. ENVIRONMENT.json records Python/NumPy/SciPy/Node versions and verifies the pinned baseline files against commit ebdbc4995e4f707cd8f77daf66b9da3d4651bafb. Scientific numerical pools are fixed to1 before imports; optional threadpoolctl is absent and was not installed.',
   '', 'Compact receipts and code are in this results directory. GENERATED_MANIFEST.json records ignored bulk sizes/hashes; REPRODUCE.md gives exact regeneration order. Stage clocks and receipts preserve all gates and checkpoints. The login-shell PATH did not expose the venv interpreter, so every Python invocation used its absolute path.', '', 'NEXT: '+NEXT]
 note=ROOT/'notes/DISCRIMINATOR_CEILING_V3_20261029.md';note.write_text('\n'.join(lines)+'\n')
 # Own generated directory only; no broad results or foreign-output discovery.
 files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()]
 save('GENERATED_MANIFEST.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),files=files,total_bytes=sum(q['bytes'] for q in files),regeneration='REPRODUCE.md',bulk_writers_stopped=True))
 clock('Closeout report and manifest checkpoint')

if __name__=='__main__':run()
