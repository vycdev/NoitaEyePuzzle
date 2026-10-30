"""Post-stop report and compact delivery artifacts, derived from frozen results."""
import study474 as S
B=S.B;O=S.O;G=S.GEN;L=S.L
NEXT='Validate the K0-NAT pilot E8 window on 64 fresh language-balanced synthetic groups using the unchanged factories.'
def f(x,n=4):return 'NA' if x is None else f'{x:.{n}f}'
def ci(v,n=3):return '['+', '.join(f(x,n) for x in v)+']'
def row(a,c):
 h=c['first_return'];return f"|{a}|{f(c['S2']['median'],1)} {ci(c['S2']['bootstrap95'],1)}|{f(c['E8']['median'])} {ci(c['E8']['bootstrap95'])}|{c['joint']}/{c['n']} {ci(c['joint95_CP'])}|{c['corner']}|{f(h['hazard_1_4'],5)}/{f(h['hazard_5_8'],5)}/{f(h['H'],3)}|"
def main():
 B.clock('Closeout before report');S.check_freeze()
 v=B.read(O/'VERDICT.json');p=B.read(O/'PILOT_FINALIZED.json');coarse=B.read(O/'COARSE.json');selection=B.read(O/'SELECTION.json');gate=B.read(O/'STAGE1.json');power=B.read(O/'POWER.json');replay=B.read(O/'REPLAY_AND_REBUILD.json');protocol=B.read(O/'PROTOCOL.json')
 assert v['verdict']=='FAILED_CONTROL' and replay['status']=='PASS'
 stage_names=[r['stage'] for r in replay['stages']]
 with (O/'CASES.csv').open('w',newline='') as stream:
  names=['stage','id','trial','language','control','dose','S2','E8','joint',*B.FLOORS,'triangle_failures','doubles']
  writer=B.csv.DictWriter(stream,fieldnames=names);writer.writeheader()
  for stage in stage_names:
   for q in B.rows(G/stage/'scores.jsonl'):writer.writerow({k:q.get(k) for k in names})
 maprows=[]
 for a,c in coarse['cells'].items():
  if a.endswith('_NULL'):continue
  h=c['first_return'];maprows.append(dict(cell=a,n=c['n'],S2=c['S2']['median'],S2_low=c['S2']['bootstrap95'][0],S2_high=c['S2']['bootstrap95'][1],E8=c['E8']['median'],E8_low=c['E8']['bootstrap95'][0],E8_high=c['E8']['bootstrap95'][1],joint=c['joint'],corner=c['corner'],h1_4=h['hazard_1_4'],h5_8=h['hazard_5_8'],H=h['H'],**{k:c['floors'][k] for k in B.FLOORS}))
 with (O/'COARSE_MAP.csv').open('w',newline='') as stream:
  w=B.csv.DictWriter(stream,fieldnames=list(maprows[0]));w.writeheader();w.writerows(maprows)
 # Descriptive published comparisons only; no new data accessed.
 reference419=[('K0',79,.323928,1),('OR4',119.5,.384643,3),('OR3',175.5,.313380,3),('OR2',255.5,.256972,5),('OR1',414,.216347,4),('OR0',533,.191930,5)]
 reference462=[(0,79.5,.4775,3),(.0625,39,.3826,0),(.125,35.5,.3994,0),(.25,32.5,.3219,0),(.5,30,.2679,1),(1,20.5,.1440,1)]
 B.save(O/'PUBLISHED_CURVES.json',dict(step419_key_levels=reference419,step462_LATE_doses=reference462,scope='Published descriptive scalars from the task and the two named notes; different cohorts, no paired inference.'))
 ss=B.rows(G/'pilot/scores.jsonl');split={}
 for q in selection['selected']:
  c=p['cells'][q['id']];split[q['id']]=dict(dose=q['dose'],development_S2=q['S2'],development_half_medians=q['half_medians'],pilot_S2=c['S2'],pilot_E8=c['E8'],pilot_joint=c['joint'],joint95_CP=c['joint95_CP'],hazards=c['first_return'])
 B.save(O/'SELECTED_CELL_SUMMARY.json',split)
 ls=['# Key/source two-lever corner — step474, October30,2026','',
 '**FAILED_CONTROL at Stage3. No unknown readable text appeared or was sought. Stage4 main was not run: 0/32 groups per cell.** The fresh K0-NAT E8 median is0.3250536865, below the frozen[0.33,0.60] pilot window by0.0049463135. Every selected cell passes the widened S2 transfer window. Physical decoding/re-encryption, no-double, null invariants and seed replay pass. The frozen control failure is binding even though the reference interval spans0.33. No doses, cells, thresholds or seeds were retuned.',
 '',
 'Start UTC2026-10-30T03:58:55Z; cap14,400 charged seconds. UTC elapsed is conservatively charged as measured awake on the owner-described nonsleeping Mac. CLOCK.jsonl records each stage and checkpoint. One serial worker, numerical/Node pools limited to1, own-process nice+10 requested with exact outcomes inPRIORITY.jsonl. All public book reads use the main clone read-only. No Eye arrays, hashes or fitted keys, no private fixture/historical answer, game/save/login/contact/external post, process intervention, system/power settings or event logs. No package installation. The98%-plus-equivalence recovery gate is unchanged and untested.',
 '',
 '## Frozen design and rehearsal','',
 'The419 key factory is imported without modification in fixed order K0,OR4,OR3,OR2,OR1,OR0. Exact462 copies retain its398 source factory, endpoint, FULL dose path, codec adapters and isomorph-block null. The scorer, exporter and independent physical instruments are pinned. The task wrapper alone permits different key levels per source group; the underlying counters are unchanged. SUF builds the exact LATE event list, omits its one atomic prefix/fork donor bundle, and applies floor(dM) of the remaining M suffix swaps to NAT. It preserves every body multiset, all36 prefix relationships and every original prefix/fork symbol. At dose1 its endpoint differs from FULL because the omitted bundle is not reinstated. Exposure is nested; a monotone response is not assumed. FULL is exact462 LATE. AIM was not included in the pre-draw design.',
 '',
 'Before any scientific draw, multiplicative linear attenuation by the published LATE full-dose S2 ratio20.5/79.5 predicted the SUF S2=67 doses '+', '.join(k+'='+f(d,6) for k,d in protocol['predictions_before_any_draw']['doses'].items())+'. This deliberately optimistic extrapolation ignores the prefix step. OR2 actually remains above the calibration band at SUF1 (S2=95); OR3 selects0.875 with S2=68.',
 '',
 'All8 verdict branches traversed serialized export→score→validate→aggregate/finalize→numerical report, each with an identical empty rebuild. The computed fixture summaries hit their intended branches;24 corrupted missing/duplicate/changed-score streams were rejected. Preparation caught and repaired one validator indentation bug: artificial rows were mistakenly asked for physical-key hashes. The failed preparation output is retained under generated/. No scientific draw occurred before the final rehearsal andFREEZE.json. SUF_INERT is a continuation qualifier; the other kill/escape rules are mutually exclusive. NULL_REACHES requires the best original cell to have at least1 corner;0/0 is not a null kill. A mismatch fixture also verifies HAZARD_SHAPE_MISMATCH.',
 '',
 '## Stage1: complete coarse map and power','',
 'Each cell uses the same4EN+4FI development groups. Dose0 is NAT at that key level; these repeated endpoints are not independent replications. Intervals below are4000 language-stratified whole-group bootstrap95 for medians; joint intervals are exact Clopper–Pearson95 for pass fractions. Every original and null retains its full scalar/floor record in the compact tables or ignored score streams.',
 '',
 '|Cell|S2 median [95%]|E8 median [95%]|Joint floors [95% fraction]|Group corner|h1–4 / h5–8 / H|','|---|---|---|---|---:|---|']
 ls += [row(a,c) for a,c in coarse['cells'].items() if not a.endswith('_NULL')]
 ls += ['', 'The six floor thresholds are18 passages,13 extras,4 offsets,69 closures,119 noncommutation and25 distinct triangle labels with zero conflicts. Closure cap70 is unchanged; UNKNOWN never passes. COARSE_MAP.csv records all six hit counts per cell, andCOARSE.json includes every own null. All scored packets have zero doubles and zero triangle conflicts.', '',
 'SUF is **not inert**. Dose1-minus0 median S2 changes at K0/OR4/OR2/OR0 are'+ '/'.join(f(gate['SUF_endpoint_S2_effects'][k],1) for k in ['K0','OR4','OR2','OR0'])+'. OR0-minusK0 is positive at all five source settings: '+ '/'.join(f(x,1) for x in gate['OR0_minus_K0_S2_effects'].values())+'. Both lever signs agree with the premise. Positive-dose cells enter[45,95], so S2_UNREACHABLE does not stop Stage1.', '',
 'The separate full-dose462PLANT control has median paired E8 shift'+f(power['physical']['median_shift'],6)+', mean shift'+f(power['physical']['mean_shift'],6)+', and bootstrap95 mean-shift interval'+ci(power['physical']['bootstrap95_mean_shift'],6)+'. It passes the frozen median shift≤−.10 and upper95<0 rules at n=8. The serialized measurement plant gives8/8 shifts exactly−.10 to1e−12. Both required power checks pass.', '',
 '## Stage2: S2-only calibration','',
 'Each of the10 key/path candidates receives16 separate development groups (8EN+8FI), reused at its five positive doses. Dose1 and four adaptive bisection levels are tested; dose0 is never eligible. Only median S2, dose and the half-split transfer medians enter selection. E8 is recorded automatically and does not enter calibration or cell ranking. The fixed key order, then SUF before FULL within a key, retains the first3 eligible cells. OR1/FULL0.75 also qualifies (S2=67.5; split74.5/54), but is fourth and is not advanced.', '',
 '|Kept cell|Dose|Calibration S2 [95%]|First8 / last8 S2|Transfer|','|---|---:|---|---|---|']
 for q in selection['selected']:ls.append(f"|{q['key']}/{q['path']}|{q['dose']}|{q['S2']} {ci(q['S2_interval'],1)}|{q['half_medians'][0]} / {q['half_medians'][1]}|PASS|")
 ls += ['', 'All50 calibration observations and splits are inCALIBRATION_S2_ONLY.json. The full scored summaries, including E8 inspected only after the completed S2-only selection file, remain inCAL_i_j.json and generated score streams.', '',
 '## Stage3: fresh pilot and binding stop','',
 'Every row below uses8 fresh groups (4EN+4FI). All retained S2 medians are within[45,95]. K0-NAT E8=0.325054 fails the fixed lower endpoint0.33; its S2=102 is descriptive, since the reference has no S2 control window. Byte-identical seed replay, physical decode/re-encryption, raw-tape legality, no-double and own-null invariants pass. The forecast was47.48 seconds for the128-original main, with13,160.63 science seconds remaining after a900-second closeout reserve. No cell was dropped for runtime. The control rule alone blocks main.', '',
 '|Cell|S2 median [95%]|E8 median [95%]|Joint floors [95% fraction]|Group corner|h1–4 / h5–8 / H|','|---|---|---|---|---:|---|']
 ls += [row(a,c) for a,c in p['cells'].items()]
 ls += ['', 'PILOT.json is the pre-control physical aggregate (its temporary PILOT_PASS label is not authoritative). PILOT_CONTROL.json, PILOT_FINALIZED.json, PILOT_REPORT.md andVERDICT.json apply FAILED_CONTROL. An attempted main command was rejected by its pre-draw authorization assertion; no main jobs or carriers exist. STAGE4_NOT_RUN.json records the exact rule blocker. No NO_TWO_LEVER_ESCAPE, TWO_LEVER_ESCAPE, TWO_LEVER_PARTIAL or NULL_REACHES population verdict is inferred from this stopped pilot.', '',
 'OR2/FULL0.3125 is descriptively in the median S2/E8 corner at79.5/0.2073, but has only1/8 joint-floor passes and0/8 complete group corners. Each other selected cell also has1/8 joint-floor passes. A pilot median corner is not a full escape. Every own null has0/8 corners. Holm-adjusted directional E8 sign tests are retained inPILOT_FINALIZED.json; the smallest adjusted pilot p-value is'+f(min(t['holm_p'] for t in p['holm_E8_tests'].values()),6)+'. They do not override the failed reference control.', '',
 'Hazards count first post-divergence returns, pooled events divided by at-risk pair clocks, separately at lags1–4 and5–8. They differ from E8/S2, which count all returns. The supplied Eye reference is h1–4=.0286,h5–8=.0403,H=1.4091. Selected original H values are1.462/1.026/1.237, all above1; no escaping main cell exists to receive a hazard-shape qualifier.', '',
 '## Placement against the two published curves','',
 'These are cross-cohort descriptive comparisons, not paired effect estimates or a family exclusion. The419 study changes key structure at a fixed source;462 changes source with K0. Both historical runs stopped at their pilot gates.', '',
 '|419 key level|Published S2 / E8|Joint /8|','|---|---|---:|']
 for a,s,e,j in reference419:ls.append(f'|{a}|{s} / {e:.6f}|{j}|')
 ls += ['', '|462 LATE dose|Published S2 / E8|Joint /8|','|---|---|---:|']
 for d,s,e,j in reference462:ls.append(f'|{d}|{s} / {e:.4f}|{j}|')
 ls += ['',
 'The two levers do compose in S2: suffix-only editing can counter the hundreds of returns induced by structured keys without changing the prefix tree. It does not uniformly move E8 down: coarse OR4/SUF0→1 is0.4212→0.4290 and OR2 is0.2925→0.3044. FULL produces much lower E8 with much lower S2. Thus the proposed additive intuition is incomplete. Eight-group reference medians still transfer poorly: K0-NAT E8 is0.4864 in coarse development and0.3251 in the fresh pilot, echoing the published419/462 reference spread. This motivates validating the pilot-control operating characteristics before another main attempt.', '',
 '## Verification and reproducibility','',
 f"Every completed physical stage replays and rebuilds identically: {len(replay['stages'])} stages, {replay['total_originals']} original carriers plus {replay['total_nulls']} own nulls, and {replay['physical_characters']:,} original plaintext characters independently decoded/re-encrypted. These counts include five repeated doses per calibration group, not that many independent source groups. Independent experimental units are8 coarse groups,160 calibration groups,8 pilot groups (176 total). Every key is also reconstructed from its eight raw swaps per letter. All score streams, first-return counts, aggregates and numerical reports agree. Input/frozen pins remain unchanged. The null preserves isomorph-block kernels, opening/fork sites, ciphertext histograms and no doubles, using2048 feasibility-conditioned transposition proposals; it has no certified uniformity or mixing law.", '',
 'This explanatory delivery wrapper is post-stop; the numerical renderer and scientific rules were frozen before draws. Bulk packets, repeated rebuilds and logs are ignored under generated/, with a SHA-256/size inventory inGENERATED_MANIFEST.json. Compact scripts, freezes, aggregate receipts and CSVs are committed. REPRODUCE.md gives exact commands, dependencies and seeds. Shared ledgers/maps, README.md andAGENTS.md are untouched; only the step474 pending handoff is written.', '',
 'NEXT: '+NEXT]
 # Fix compact identifiers to plain spaced prose without altering table data.
 import re
 ls=[re.sub(r'(?<=[a-z])(?=[0-9\[])',' ',re.sub(r'\b(in|under|and|at|of|with|from|is|are|to)(?=[A-Z])',r'\1 ',line)).replace('UTC2026','UTC 2026') if not line.startswith('|') else line for line in ls]
 note='\n'.join(ls)+'\n';(B.ROOT/'notes/KEY_SOURCE_TWO_LEVER_CORNER_20261030.md').write_text(note)
 pending='''The two levers moved repeat counts in opposite directions, and suffix edits preserved the full opening tree while reducing repeat counts substantially. No unknown readable text appeared; the fresh pilot failed its frozen reference control, so the main study was not run.\n\n|Tier|Hypothesis and expected observation|Test|Result|Numerical receipt|\n|---|---|---|---|---|\n|1|Structured keys plus prefix-preserving late suffix edits can jointly reach the Eye scalar corner while retaining six floors.|Frozen 20-cell, 8-group map; 10 × 16-group S2-only positive-dose calibrations; 8-group fresh pilot with own block nulls and independent physical replay.|UNCLEAR — FAILED_CONTROL at Stage 3; no main or family exclusion.|SUF endpoint S2 shifts−45.5/−68/−155.5/−259. Selected OR4/SUF.375,OR3/SUF.875,OR2/FULL.3125 pilot S2/E8=60/.4400,62.5/.2971,79.5/.2073; each joint 1/8 and corner 0/8. K0-NAT E8=.325054<.33 frozen floor. See [report](../KEY_SOURCE_TWO_LEVER_CORNER_20261030.md) and [receipts](../../results/key_source_two_lever_corner_20261030/VERDICT.json).|\n\nNEXT: '''+NEXT+'\n'
 (B.ROOT/'notes/pending/step474_IDEAS_ROWS.md').write_text(pending)
 B.save(O/'REPORT_VALIDATION.json',dict(status='PASS',all_coarse_cells_present=all(a in note for a in coarse['cells'] if not a.endswith('_NULL')),selected_cells_present=all(q['id'] in note.replace('/','_') or q['key']+'/'+q['path'] in note for q in selection['selected']),contains_binding_control='0.3250536865' in note,main_groups=0,verdict=v['verdict']))
 B.clock('Closeout report checkpoint')
if __name__=='__main__':main()
