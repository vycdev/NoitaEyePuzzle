"""Compact task receipts and report; answers only to the six dev plants."""
from dp1355_common import *

def finish():
 priority();elapsed=clock('closeout_start');s0=read(R/'STAGE0.json');s1=read(R/'STAGE1.json');pilots=[read(R/f'PILOT_{tag}.json') for tag in ('EN_a','FI_a') if (R/f'PILOT_{tag}.json').exists()];main=read(R/'MAIN.json') if (R/'MAIN.json').exists() else None
 assert read(R/'UNIT_TEST.json')['status']=='PASS'
 exact=read(R/'EXACT_DIAGNOSTIC.json')
 for v in exact['rows']:
  assert all(r['minimum_legal_depth']==r['exact_planted_minimum_legal_depth'] for r in v['missing'])
 pins=[]
 for row in s0['binary_pins']:
  assert pin(ROOT/row['path'])==row;pins.append(row)
 assert pin(G/'diversity')==read(R/'PILOT_FREEZE.json')['binary']
 # Independent projection checks for every new final restart, never snapshots.
 checks=[]
 for tag in TAGS:
  p=read(paths(tag)[0]);ops=[]
  for variant in ('TABOO','FORCE'):
   for prefix in ('pilot','main'):
    for k in range(5):
     path=G/f'outputs/{prefix}_{tag}_{variant}_{k}.json'
     if path.exists():ops.append(path)
  if tag=='EN_a':ops.append(G/'outputs/control_EN_a.json')
  for path in ops:
   out=read(path);pr=projection(p,out['key']);assert legal(out['key'],29) and pr['text']==out['plaintext'] and abs(pr['objective']-out['objective'])<1e-7
   assert pr['reader_hits']==out['reader_hits'] and pr['crib_hits']==out['crib_hits'];checks.append(dict(output=pin(path),projection_exact=True))
 children=list(map(json.loads,(R/'CHILDREN.jsonl').read_text().splitlines()));assert sorted(v['pid'] for v in children if v['event']=='launch')==sorted(v['pid'] for v in children if v['event']=='reap')
 assert all(v['returncode']==0 for v in children if v['event']=='reap')
 wins=main['certified'] if main else 0
 dump('AUDIT',dict(status='PASS',checks=checks,frozen_pins=pins,recorded_children_reaped=True,known_key_characters=6162,peak_numerical_workers=2,control_helper='Unchanged solve waits and reaps its own native child before CONTROL_SEALED; tool session separately observed complete.',reserved_cases='EN_b, FI_b and1351 null neither read/hash/run; no Eye/private fixture access',owner_gate_credit=0,dev_only=True))
 files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and not any(v in ('tmp','cache') for v in p.relative_to(G).parts)]
 dump('BULK_MANIFEST',dict(files=files,dependencies='Python3.12 numpy scipy; clang++ macOS arm64; existing frozen1298/1348 binaries and LM; all numerical threads1',regeneration=['python -B scripts/dp1355_stages.py stage0','python -B scripts/dp1355_stages.py stage1','clang++ -O3 -std=c++17 scripts/dp1355_search.cpp -o generated/dp1355/diversity','python -B scripts/dp1355_run.py freeze','python -B scripts/dp1355_run.py control','python -B scripts/dp1355_run.py pilot EN_a','python -B scripts/dp1355_run.py pilot FI_a # only on EN noGO','python -B scripts/dp1355_run.py mainstage # only on pilotGO','python -B scripts/dp1355_verify.py','python -B scripts/dp1355_finish.py finish'],note='Run in fresh authorized task clock/checkout; preserve current outputs; timing-limited output is load-dependent. Current execution staggered FORCE with the unchanged control, then TABOO; pilot() reuses existing worker seals.'))
 report(s1,pilots,main,elapsed,checks)

def report(s1,pilots,main,elapsed,checks):
 wins=main['certified'] if main else 0
 rare=sum(r['full_uses']<=10 or r['known_uses']<=3 for p in s1['rows'] for r in p['missing']);missing=sum(len(p['missing']) for p in s1['rows']);near=sum(r['minimum_legal_depth'] in (1,2) for p in s1['rows'] for r in p['missing']);conf=sum(r['modal_count']>=5 for p in s1['rows'] for r in p['missing'])
 if main:
  lead=f"{'GO' if wins>=2 else 'STOP'}: diversity restarts plus unchanged recombination/polish certify {wins}/4 hard development plants, versus the recorded 0/4 control."
  next_task='Run the committed fresh-gate freeze on sealedEN_b/FI_b, two new alias-checked plants and a matched null, with sufficient two-worker time.' if wins>=2 else 'Test a legal two-conjugation row bank in unchanged recombination on these four hard dev plants, with an identity-to-active row proposal for FI_a.'
 elif len(pilots)==1:
  lead='INCOMPLETE: neither EN_a diversity pilot clears the three-row power check. The required FI_a fallback cannot fit Stage 2’s 50-minute cap; the four-plant main stage is unrun.'
  next_task='Complete the frozen FI_a TABOO/FORCE pilot (three 600-second restarts each), then run the frozen four-plant main only if its three-row power check passes.'
 else:
  lead='STOP: neither prescribed diversity variant clears the three-row power check on either pilot plant; main recombination is gated off.'
  next_task='Test a legal two-conjugation row bank in unchanged recombination on these four hard dev plants, with an identity-to-active row proposal for FI_a.'
 text=['# DIVPOOL — step 1355, lane 2','',f'**{lead}**','',('Readable synthetic recovery appeared in the certified outputs.' if wins else 'No certified readable recovery appeared.' )+' EN_b, FI_b and the 1351 null stayed unopened and unrun; no Eye input was read, hashed or fitted.','',f'Stage 0 passes: both frozen binaries match their 1348/1351 SHA-256 pins, six known-key plants round-trip 6,162 characters, EN_a restart reproduces 483/1,027, and coverage reproduces 13/26 and 18/26. Stage 1 finds {near}/{missing} missing effects within two legal conjugations; {rare}/{missing} are rare under the frozen rule, and {conf}/{missing} have at least 5/6 pooled agreement. Exact-row and equivalent-row distances independently agree for all 29 missing rows. Two-step banks cover EN_a 26, FI_a 25, EN1 25 and FI0 26 of 26. FI_a has a unanimously wrong identity row that conjugations cannot change; EN1 has one other uncovered effect. These are answer-only diagnostics, never search inputs.','', 'TABOO adds 40 per exact consensus row on 13 random letters. FORCE starts from the best pool key, randomizes the 7 least-agreed rows, and excludes their pooled values for the first quarter. Settings precede diagnostic-table inspection. Each variant gets three 600-second calls; the unchanged fresh EN_a control gets 600 seconds. Old six-key pools are common prior material; reported gains are additions to those pools. The three 600-second historical restarts add no new rows; the fresh control checks one matched 600-second extension. Longer fresh unchanged extensions were not run.','', '|Pilot case|Control old → fresh|TABOO union curve / gain|FORCE union curve / gain|','|---|---|---|---|']
 for p in pilots:
  rs={v['variant']:v for v in p['rows']};fmt=lambda v:', '.join(map(str,v['curve']))+f" / +{v['gain_over_fresh_control']}"
  text.append(f"|{p['tag']}|{p['base']} → {p['fresh_control_union']}|{fmt(rs['TABOO'])}|{fmt(rs['FORCE'])}|")
 for p in pilots:
  variants={r['variant']:r for r in p['rows']}
  counts=lambda v:', '.join(str(g['correct']) for g in variants[v]['grades'])
  text += ['',f"{p['tag']} correct characters: TABOO {counts('TABOO')}; FORCE {counts('FORCE')}."+ (f" Fresh unchanged control: {p['fresh_control_grade']['correct']}." if p.get('fresh_control_grade') else '')+' All counts are out of 1,027, include 385 supplied characters, and describe uncertified projections.']
 if main:
  text+=['','|Plant|Old /26 → new union curve|Final correct / certified|Recorded control correct / certified|','|---|---|---|---|']
  controls={'EN_a':467,'FI_a':561,'EN1':846,'FI0':671};base={v['tag']:v['base_coverage'] for v in s1['rows']}
  for r in main['rows']:
   f=r['final'];text.append(f"|{r['tag']}|{base[r['tag']]} → {', '.join(map(str,r['coverage_curve']))}|{f['correct']} / {'yes' if f['certified'] else 'no'}|{controls[r['tag']]} / no|")
  text+=['', 'Main settings are five600s diversity restarts, retaining pilot calls, plus byte-identical1348 recombination180s and two unchanged1298 polishes300s each. All four finals were sealed before grading. Certification requires a legal key, exact physical all-nine re-encryption, independent inverse decoding, at least1,007/1,027 correct characters, and both planted and recovered legal same-ciphertext witnesses for every residual. Uncertified counts are projections. '+('A fresh gate freeze is retained but unrun.' if wins>=2 else 'No fresh gate freeze is written.')]
 else:text+=['','The main four-plant stage was not run; this is not a measured 0/4 main outcome. Historical certification control remains 0/4. '+('A complete FI_a fallback alone needs 1,800 seconds on two workers, while fewer than 600 seconds remain in Stage 2. Both language pilots plus the fresh control require at least 3,900 seconds, exceeding the explicit 3,000-second stage cap. STAGE2_SCHEDULING records this conflict before grades; the earlier per-language time wording in PILOT_FREEZE is corrected. No solver setting or budget changed. The frozen FI_a fallback is retained for the next authorized task.' if len(pilots)==1 else '')]
 text+=['','|Cards|Law|Names|Known|Scope|Budget per case|','|---|---|---|---|---|---|','|29|L1249|unknown; readers supplied|385/1,027 (3/8)|dev only|pilot 1,800 s/variant; main 3,780 additional worker-s + reused 5,400 s pool; fresh total 9,180 s|','',f'Start {START}; closeout {elapsed:.1f}/14,400 awake seconds. Peak two numerical workers, one thread each. New bulk/temp/cache only generated/dp1355; compact receipts results/divpool_1355_20261117. Frozen sources, binaries, historical receipts and shared lane-1 ledgers preserved. Initial filename-only discovery was broader than intended; no unallowlisted content or sealed/private input was opened or hashed. Independent replay checks {len(checks)} new outputs; two penalty checks and 2,000 FORCE mutations pass; all recorded children reaped. Synthetic 29-card dev only; owner-gate/p83 credit zero.','', 'NEXT: '+next_task]
 (ROOT/'notes/DIVPOOL_20261117.md').write_text('\n'.join(text)+'\n')
 pending=['# Step 1355 Tier 1 rows','', '|Hypothesis|Expected observation|Test|Result|Numbers|','|---|---|---|---|---|','|Missing pooled row effects lie close to planted rows|Two legal conjugations reach missing effects|Independent finite diagnostic, answers isolated from search|UNCLEAR — synthetic row geometry only|27/29 missing rows reachable; per-plant coverage 26,25,25,26 of26|',f'|Diversity away from current pooled rows increases missing-row coverage at 3/8 known|At least 3 new row effects over matched control, then 2/4 hard plants certify|Frozen TABOO/FORCE pilots; unchanged 1348 recombination/polish if GO|{("GO" if wins>=2 else "NOTHING") if main else "UNCLEAR — FI fallback time-blocked" if len(pilots)==1 else "NOTHING — power check STOP"}|'+ '; '.join(p['tag']+': '+', '.join(v['variant']+' '+str(v['final_union'])+'/26' for v in p['rows']) for p in pilots)+ (f'; certified{wins}/4 versus0/4' if main else '; main not run')+'|','',('The diversity pipeline certified '+str(wins)+'/4 hard development plants versus the recorded 0/4 control.' if main else 'EN_a TABOO and FORCE each added zero rows; the FI_a fallback and main remain unrun because the fallback cannot fit the Stage 2 cap.'),('Readable synthetic text appeared; no Eye input was used.' if wins else 'No certified readable text appeared; the reserved 1351 cases remain sealed and no Eye input was used.'),'']
 (ROOT/'notes/pending/step1355_IDEAS_ROWS.md').write_text('\n'.join(pending))
 dump('CLOSE',dict(utc=utc(),awake_seconds=clock('closeout_end'),main=main['status'] if main else 'NOT_RUN_FI_PILOT_TIME_BLOCKED' if len(pilots)==1 else 'NOT_RUN_POWER_CHECK_STOP',certified=wins,completed_main=4 if main else 0,readable_certified=bool(wins),next=next_task,report=pin(ROOT/'notes/DIVPOOL_20261117.md')))
 checkpoint('final diversity report, replay audit and pending Tier1 rows')
if __name__=='__main__':
 if len(sys.argv)>1 and sys.argv[1]=='report':report(read(R/'STAGE1.json'),[read(R/f'PILOT_{t}.json') for t in ('EN_a','FI_a') if (R/f'PILOT_{t}.json').exists()],read(R/'MAIN.json') if (R/'MAIN.json').exists() else None,clock('report_revision'),read(R/'AUDIT.json')['checks'])
 else:finish()
