"""Post-stop explanatory wrapper; frozen numerical render and scientific rules unchanged."""
import ladder as L
import csv,hashlib,sys
B=L.B;O=L.OUT;G=L.GEN;R=B.ROOT
B.clock('Closeout before report');L.check_freeze()
power=B.read(O/'POWER.json');assert power['verdict']=='FAILED_CONTROL' and not power['main_authorized']
z=B.read(O/'PILOT_FINALIZED.json');assert z['verdict']=='FAILED_CONTROL'
sel=B.read(O/'DOSE_SELECTION.json');curves=B.read(O/'DOSE_CURVES.json');rep=B.read(O/'REPLAY.json')
frontier_path=R/'results/structured_key_dose_frontier_20261030/PILOT.json';front=B.read(frontier_path)
B.save(O/'FRONTIER419_REFERENCE.json',dict(pin=B.pin(frontier_path),scope='Saved8-group pilot from419, cross-cohort descriptive only; its main was forbidden',rows={a:dict(E8=c['E8']['median'],S2=c['S2']['median'],joint=c['joint'],n=c['n']) for a,c in front['cells'].items() if not a.endswith('_NULL')}))
B.save(O/'STAGE3_NOT_RUN.json',dict(status='NOT_RUN',groups_per_arm=0,reason='Frozen stage2 matched-arm pilot S2 control failed: LATE/AIM/PLANT doses0 have median96.5>85. Main is forbidden; no dose replacement or dropping failed arms.',external_blocker='owner rule forbids main after control failure',time_limit_blocker=False))
B.save(O/'VERDICT.json',dict(verdict='FAILED_CONTROL',primary_stop='matched_pilot_S2',failed_arms={a:s for a,s in power['pilot_S2'].items() if not 50<=s<=85},main_groups=0,readable_unknown_text=False,replay_wrapper_failure_retained=True,scientific_scope='pilot only; no family exclusion, source escape, recovery-gate credit or Eye fit'))
# CSV products carry every measured dose, pilot packet, floor and hazard.
with (O/'DOSE_CURVES.csv').open('w') as f:
 w=csv.writer(f,lineterminator="\n");w.writerow(['arm','dose','S2_median','S2_lo95','S2_hi95','E8_median','E8_lo95','E8_hi95','joint','n'])
 for a,curve in curves.items():
  for c in curve:w.writerow([a,c['dose'],c['S2'],*c['S2_interval'],c['E8'],*c['E8_interval'],c['joint'],c['n']])
 for a,c,d in [('NAT',B.read(O/'DOSE0.json')['cells']['NAT'],0),('REFRAIN',B.read(O/'REFRAIN_DEVELOPMENT.json'),1)]:w.writerow([a,d,c['S2']['median'],*c['S2']['bootstrap95'],c['E8']['median'],*c['E8']['bootstrap95'],c['joint'],c['n']])
ss=B.rows(G/'pilot'/'scores.jsonl')
with (O/'PILOT_CASES.csv').open('w') as f:
 w=csv.writer(f,lineterminator="\n");w.writerow(['id','trial','language','dose','S2','E8','joint','corner',*B.FLOORS,'closures_status','doubles','triangle_failures'])
 for s in ss:w.writerow([s['id'],s['trial'],s['language'],s['dose'],s['S2'],s['E8'],s['joint'],L.corner(s),*[s[k] for k in B.FLOORS],s['closure_status'],s['doubles'],s['triangle_failures']])
# Compact access audit from each exact-allowlist worker receipt.
seen=set()
for p in sorted(G.glob('*_raw.jsonl.IO.json')):seen.update(B.read(p))
allowed={x['path'] for x in B.read(O/'INPUTS.json')['paths']};assert all(p.startswith(str(O)+'/') or p in allowed for p in seen)
B.save(O/'ACCESS_AUDIT.json',dict(status='PASS',observed_paths=sorted(seen),main_clone='read-only pinned public corpora only',forbidden_input_reads=False,initial_filename_discovery='Initial rg --files notes results listed names beyond the exact pinned paths; filenames only, no discovered raw/private/Eye content opened or hashed. All later content reads were named and allowlisted.',shared_ledger_edits=False,worker_streams=[p.name for p in sorted(G.glob('*_raw.jsonl.IO.json'))]))

def fmt(x,d=4):return f'{x:.{d}f}' if isinstance(x,(int,float)) else str(x)
def ci(xs,d=4):return '['+', '.join(fmt(x,d) for x in xs)+']'
ls=['# K0 source S2-matched ladder v2 — step462, October30,2026','',
 '**FAILED_CONTROL. No unknown readable text appeared or was sought. Stage3 main is NOT RUN (0/32 groups per arm).** The fresh pilot violates the frozen matched-arm S2 window: LATE, AIM and PLANT, each selected at dose0, have S2 median96.5, above85. NAT’s calibrated E8 window, the full-dose physical PLANT and the serialized.10 measurement plant all pass. Failed arms were not discarded, doses were not retuned, and no main was generated.','',
 f"Start UTC **{B.read(O/'START.json')['start_utc']}**; cap14,400 measured-awake seconds, conservatively charging UTC elapsed on the owner-described nonsleeping Mac. Freeze UTC **{B.read(O/'FREEZE.json')['utc']}**. CLOCK.jsonl records each stage and checkpoint. One serial numerical/Node worker; all numerical/Node pools set to1. Own-process priority requests and any sandbox denials are retained in PRIORITY.jsonl. All new writes are this task directory, its ignored generated area, this note and the single step462 pending handoff. Initial filename-only discovery listed results names beyond the exact pinned paths; no discovered raw/private/Eye content was opened or hashed, and all later content reads were named and allowlisted.",'',
 '## Frozen design and rehearsal','',
 'The pinned398 canonical source/key factory, K0 emit-before-pull encoder, scorers, exporter and physical inverse-location audit are reused. The source398 endpoint function and source/key adapters are byte-identical; REPLAY.json checks this. Public book reads point to the main checkout’s data root and stay read-only. The nine lengths, all36 prefix-tree relationships and each body’s exact letter multiset are preserved. No Eye array or hash is read, and only the supplied scalar comparison targets are used. No unknown-key inference or recovery-gate attempt occurs.','',
 'There are eight source arms including NAT; no new transfer-formula arm is added. For each late arm, a plaintext-only path maps NAT to its exact398 endpoint through nested exact-bag edit bundles. Prefix/fork replacements and their donor swaps form one atomic bundle across the nine bodies; suffix swaps then fix target positions without revisiting fixed positions. Dose d applies floor(dM) of M bundles (all at1). Exposure is monotone, while S2 and E8 responses need not be. The prefix bundle creates a step at a small positive dose; this path is not a claim of a smooth causal source mechanism. REFRAIN retains its398 setting.','',
 'All seven requested verdict branches traversed the real serialized exporter → scorer → validator → aggregator/finalizer → numerical report and an empty rebuild. Each fixture’s computed summary was checked before export. All7 branch rebuilds and21 missing/duplicate/changed-score rejection tests pass, with zero recorded fixture repairs. Two development physical groups across8 arms and208 additional source-dose checks validate the exact endpoints, bags, tree and nested exposure. Code, dose rules, seed lists and verdicts were sealed in FREEZE.json before development calibration and all fresh pilot draws.','',
 'The frozen main kill order is FAILED_CONTROL, NULL_REACHES, NO_SOURCE_ESCAPE, SOURCE_ESCAPE, SOURCE_PARTIAL. The best arm ranks by observed per-group corner count, then E8, distance of S2 from67, then name. A group corner requires E8≤.227, S2 in[55,80], and all six floors. NULL_REACHES compares the best arm’s own null count with its original count, literally including0≥0; this convention was frozen and rehearsed. A source escape requires an arm median E8≤.227, median S2 in[55,80] and at least10/32 joint-floor passes. No plausible-text restriction or additional undeclared gate is added. Holm correction covers the two directional E8 sign tests for each matched arm; these p-values are reported separately from the explicitly requested median/CI verdict rules.','',
 '## Stage1: S2-only dose calibration','',
 'The same4EN+4FI development groups are reused at all six levels per dosed arm: endpoints0/1 and four adaptive bisection midpoints. Only S2 controls bisection and selection; E8 is recorded without entering any decision. Selection minimizes |median S2−67| among observed doses in[55,80], with lower-dose ties. REFRAIN is measured once at fixed1. All eight arms are retained.','',
 '|Arm|Chosen dose|Development S2 median [bootstrap95]|Development E8 median [bootstrap95]|Joint /8|','|---|---:|---|---|---:|']
for a in L.ARMS:
 if a=='NAT':d=0;c=B.read(O/'DOSE0.json')['cells']['NAT'];s,e,j=c['S2'],c['E8'],c['joint']
 elif a=='REFRAIN':d=1;c=B.read(O/'REFRAIN_DEVELOPMENT.json');s,e,j=c['S2'],c['E8'],c['joint']
 else:
  d=sel['chosen'][a];r=next(x for x in curves[a] if x['dose']==d);s=dict(median=r['S2'],bootstrap95=r['S2_interval']);e=dict(median=r['E8'],bootstrap95=r['E8_interval']);j=r['joint']
 ls.append(f"|{a}|{d}|{fmt(s['median'],1)} {ci(s['bootstrap95'],1)}|{fmt(e['median'])} {ci(e['bootstrap95'])}|{j}|")
ls+=['',
 'LATE/AIM/PLANT have no tested **positive** dose in the development S2 band; their admissible dose0 is exactly NAT, which has development S2=79.5. The frozen rule includes0, so these are S2_MATCH at zero exposure, not S2_UNREACHABLE. They supply no distinct source-intervention evidence and are not independent NAT replications. The next section shows why their apparent development match did not transfer.','',
 '## Stage2: fresh pilot and binding stop','']
ls.append(L.render(z))
ls+=['All confidence intervals above are4000-replicate, language-stratified whole-group bootstrap95 intervals for medians. The joint interval is exact Clopper–Pearson95 for the pass fraction, not a bootstrap median. These eight-group pilot estimates are descriptive; no main or population escape/exclusion claim follows.','',
 '|Control|Observed|Result|','|---|---|---|',
 f"|NAT E8 in[.33,.60]|{fmt(z['cells']['NAT']['E8']['median'])}|PASS|",
 f"|Full PLANT paired E8 shift|median {fmt(power['physical_plant']['median_shift'])}; mean {fmt(power['physical_plant']['mean_shift'])}, bootstrap95 {ci(power['physical_plant']['bootstrap95_mean_shift'])}|PASS|",
 '|Serialized exact.10 plant|8/8 paired shifts −.10 within1e−12|PASS|',
 '|Every matched pilot S2 in[50,85]|M0 81; M1 69; M3 74.5; REFRAIN 53; LATE/AIM/PLANT96.5|FAIL|',
 '|Every projected32-group E8 half-width>.07|False; M0, the NAT-equivalent settings and REFRAIN have half-width≤.07|Power does not stop; control failure takes priority|','',
 '|Arm|Projected32-group bootstrap95 half-width|','|---|---:|']
for a,w in power['projected32_halfwidth'].items():ls.append(f'|{a}|{fmt(w,6)}|')
ls+=['',
 'PLANT_FULL is the full-dose398PLANT power control, additional to the matched PLANT setting at0; it is not a ninth source law. Its pilot E8 is.171429 while S2 is22 and joint floors0/8. This is the same late-versus-rare tradeoff being diagnosed, not a matched source escape. M0/M1/M3 reach pilot S2 near the requested band, but their E8 medians are.3860/.4129/.3449, above.227. These observations do not authorize bypassing the failed global pilot control.','',
 'PILOT.json contains the pre-power physical aggregate and its temporary PILOT_PASS label; POWER.json, PILOT_FINALIZED.json, PILOT_REPORT.md and VERDICT.json apply the mandatory power/control decision and are authoritative for the task.','',
 '## Full development dose response and419 comparison','',
 'The following are every dose actually tested, with eight groups per setting. Endpoints at0 are exact NAT; repeated values are not additional independent evidence. Full intervals are in DOSE_CURVES.csv and the per-stage tables.','',
 '|Arm|Dose|S2 median|E8 median [bootstrap95]|Joint /8|','|---|---:|---:|---|---:|']
for a,curve in curves.items():
 for c in sorted(curve,key=lambda x:x['dose']):ls.append(f"|{a}|{c['dose']}|{fmt(c['S2'],1)}|{fmt(c['E8'])} {ci(c['E8_interval'])}|{c['joint']}|")
ls+=['','NAT’s development point is S2/E8=79.5/'+fmt(B.read(O/'DOSE0.json')['cells']['NAT']['E8']['median'])+'; fixed REFRAIN is59.5/'+fmt(B.read(O/'REFRAIN_DEVELOPMENT.json')['E8']['median'])+'.','',
 'The419 frontier below changes keys, while this study fixes K0 and changes source order. Cohorts differ and both studies stopped at pilot gates, so placement is descriptive rather than a paired effect or a complete K0 frontier.','',
 '|419 setting|S2 median|E8 median|Joint /8|','|---|---:|---:|---:|']
for a,c in front['cells'].items():
 if not a.endswith('_NULL'):ls.append(f"|{a}|{fmt(c['S2']['median'],1)}|{fmt(c['E8']['median'])}|{c['joint']}|")
ls+=['',
 'The structured419 low-E8 points have S2 in the hundreds. Its ring-random R8 point is S2/E8=72/.3872; this study’s positive Markov-surrogate matched doses have development S2/E8=60.5/.5014,67/.5252 and64.5/.5293. No comparison here establishes a source that combines repeat level66 and E8≤.227 while retaining floors.','',
 '## First-return hazards — descriptive pilot only','',
 'For each of the36 message pairs, censor at its first post-divergence ciphertext equality or the end of the available64-lag window. Each bin hazard is pooled first events divided by at-risk pair-clock opportunities. H=h5–8/h1–4, so values above1 indicate later hazard. These hazards count first events; E8/S2 count every return and are different statistics. The supplied Eye reference is.0286/.0403, H='+fmt(.0403/.0286)+'.','',
 '|Arm|h1–4|h5–8|H|','|---|---:|---:|---:|']
for a,c in z['cells'].items():
 h=c['first_return'];ls.append(f"|{a}|{fmt(h['hazard_1_4'],6)}|{fmt(h['hazard_5_8'],6)}|{fmt(h['H'])}|")
ls+=['',
 '## Verification, provenance and limits','',
 f"All completed stages regenerate byte-identical physical streams, serialized carriers, scores, aggregates and numerical reports: {rep['originals']} original carriers plus{rep['originals']} own nulls, {rep['scored_packets']} scored packets and {rep['physical_characters']:,} original plaintext characters independently decoded and re-encrypted. This count includes repeated NAT carriers across development dose levels and zero-dose aliases, not that many independent groups. The experimental units are the8 development groups reused across doses,8 fresh pilot groups, and2 earlier physics-check groups. Every original has exact bags/tree, legal universally inactive no-double guard and supplied-key replay; all own nulls preserve their opening/fork sites, body ciphertext histograms and inherited isomorph blocks. Every packet’s lag counts/opportunities and first-return hazards are independently recounted. A separately runnable empty-directory rebuild also reproduces all8 completed physical/score/table/report stages and the power decision; INDEPENDENT_REBUILD.json records it. The graph/triangle and172 scalar definitions are shared pinned dependencies, not newly independent definitions.",'',
 'Own nulls use a common protected-block relabeling and residual histogram-conditioned shuffling,2048 feasibility-conditioned transposition proposals. They have no uniformity or mixing certificate. All original/null scalar distributions and six individual floor counts remain in compact pilot tables and PILOT_CASES.csv. Floor thresholds are18 passages,13 extras,4 offsets,69 closures,119 noncommutation and25 distinct triangle labels with zero conflicts; UNKNOWN closure searches cannot pass. All scored packets have zero adjacent doubles and zero triangle conflicts.','',
 'A post-freeze replay-wrapper assertion was retained: its in-memory power dictionary used integer trial keys while the loaded JSON used string object keys. The eight stage regenerations and numerical reports had already matched; comparing through the actual JSON serialization contract also matches every power value and the serialized measurement plant byte for byte. No frozen code, rule, dose, seed or output was changed. REPLAY_WRAPPER_CORRECTION.json records the initial failure and the corrected wrapper check. A separate post-stop delivery assertion caught a stripped numerical heading; the wrapper now includes the entire frozen numerical report verbatim, with no numerical change, as recorded in CLOSEOUT_CORRECTIONS.json. FAILED_CONTROL remains binding; this receipt correction supplies no main authorization.','',
 'The S2 calibration rule is blind only to the recorded E8 decision field; this is not unknown-plaintext blinding. The source and key are supplied for simulation and physical checks. Medians from8 development groups can transfer poorly; this study observes exactly that at the zero-dose boundary. The atomic prefix bundle and the six-dose resolution limit what the tested path can establish. No full source family is excluded, and the late-source gap constraint is required only at the exact full-dose endpoint, not at intermediate doses.','',
 'The frozen numerical renderer was rehearsed before freeze; this explanatory delivery wrapper is post-stop. Bulk outputs remain ignored with SHA-256/size inventory in GENERATED_MANIFEST.json. Exact commands, seeds and dependency pins are in REPRODUCE.md, INPUTS.json and FREEZE.json. The initial absent python alias was handled by using the explicit owner venv; no package installation occurred. No private fixture, historical answer, game/save/login, outside contact/post, other-process intervention, system/power setting or event-log access occurred. Git synchronization is the authorized repository delivery. Shared ledgers/maps and AGENTS.md were not edited, and the98%-plus-equivalence recovery gate is unchanged and untested.','',
 'NEXT: On synthetic K0 groups, test a continuous prefix-preserving late-gap dose and validate its S2 calibration on a separate development cohort before another fresh pilot.','']
report='\n'.join(ls);(R/'notes/K0_SOURCE_S2_MATCHED_LADDER_20261030.md').write_text(report)
summary='K0’s calibrated NAT E8 window and both lateness plants pass, but the source ladder stops because zero-dose LATE/AIM/PLANT transfer from development S2=79.5 to pilot96.5, above the frozen85 ceiling. Positive M0/M1/M3 doses reach pilot S2=81/69/74.5 with E8=.3860/.4129/.3449; no main or readable unknown text follows.'
pending='''# Step462 — lane2 Tier1 handoff\n\n'''+summary+'''\n\n|ID|Hypothesis / expected observation|Screen and result|Status|\n|---|---|---|---|\n|step462 K0 source S2-matched ladder v2|A source-only dose can preserve S2≈66 while shifting returns to E8≤.227 with all six floors.|Six S2-only development doses per late arm, fixed REFRAIN, fresh4EN4FI pilot and own block nulls. FAILED_CONTROL: LATE/AIM/PLANT select0, then pilot S2=96.5>85; main0/32. NAT E8=.3403; fullPLANT paired median shift−.2634, mean95[−.3115,−.1847]; exact.10 plant passes. M0 d.125 S2/E8=81/.3860, M1 d.25 69/.4129, M3 d.125 74.5/.3449; joint2/2/3of8. All432 original-carrier and432 null replays match; retained post-freeze JSON-key wrapper failure documented.|UNCLEAR — pilot control stop; no source escape or family exclusion.|\n\nReport: [K0_SOURCE_S2_MATCHED_LADDER_20261030.md](../K0_SOURCE_S2_MATCHED_LADDER_20261030.md). Compact receipts: results/k0_source_s2_matched_ladder_20261030/. No Eye input/hash/fit, unknown-key recovery, gate credit or readable unknown text.\n\nNEXT: On synthetic K0 groups, test a continuous prefix-preserving late-gap dose and validate its S2 calibration on a separate development cohort before another fresh pilot.\n'''
(R/'notes/pending/step462_IDEAS_ROWS.md').write_text(pending)
# Validation uses all table rows and the actual frozen report as a literal component.
assert L.render(z) in report and '**FAILED_CONTROL.' in report
assert all(f'|{a}|' in report for a in z['cells'])
assert len(curves)==6 and all(len(c)==6 for c in curves.values())
B.save(O/'REPORT_VALIDATION.json',dict(status='PASS',frozen_numerical_report_included_verbatim=True,pilot_rows=len(z['cells']),dose_curve_rows=sum(map(len,curves.values())),main_not_run=True,authoritative_verdict=z['verdict'],explanatory_wrapper='post-stop; frozen numerical renderer remains unchanged'))
B.clock('Closeout report checkpoint')
