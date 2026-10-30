"""Inventory task-owned bulk only; exact historical copies/pins are read-only."""
import study474 as S
B=S.B;O=S.O;G=S.GEN
S.check_freeze();B.clock('Closeout before manifest')
old=B.ROOT/'results/k0_source_s2_matched_ladder_20261030';key=B.ROOT/'results/structured_key_dose_frontier_20261030'
copies=[]
for name,target in [('source.cjs',old/'source.cjs'),('tc109.cjs',old/'tc109.cjs'),('encoders.cjs',old/'encoders.cjs'),('block_null.cjs',old/'block_null.cjs'),('endpoint462.cjs',old/'worker.cjs'),('physical419.py',key/'physical419.py')]:
 a=B.pin(O/name);b=B.pin(target);assert a['bytes']==b['bytes'] and a['sha256']==b['sha256'];copies.append(dict(local=a,inherited=b,byte_identical=True))
B.save(O/'ACCESS_AND_COPY_AUDIT.json',dict(status='PASS',copies=copies,inherited_input_pins_unchanged=True,own_code_freeze_unchanged=True,books_root='/Users/vycdev/code/NoitaEyePuzzle',scientific_read_policy='The unchanged endpoint module verifies the exact INPUTS closure and installs an exact-path read guard; source module additionally rejects scratch and Eye-derived paths. No Eye read/hash/fit.',write_scope=['results/key_source_two_lever_corner_20261030/','notes/KEY_SOURCE_TWO_LEVER_CORNER_20261030.md','notes/pending/step474_IDEAS_ROWS.md','authorized Git metadata'],helper_processes='all one-worker Node children exited; no unrelated process intervention'))
files=[]
for p in sorted(G.rglob('*')):
 if p.is_file():
  x=B.pin(p);x['path']=str(p.relative_to(O));files.append(x)
B.save(O/'GENERATED_MANIFEST.json',dict(algorithm='SHA-256',root='results/key_source_two_lever_corner_20261030',files=files,total_files=len(files),total_bytes=sum(x['bytes'] for x in files),regeneration='REPRODUCE.md; prepare, coarse, calibrate, pilot; then verify474.py and deliver474.py. Main forbidden by failed control.',no_generated_files_staged=True))
B.save(O/'FINISH.json',dict(utc=B.dt.datetime.now(B.dt.timezone.utc).isoformat(),charged_seconds=B.clock('Research/verification/report finish checkpoint'),verdict='FAILED_CONTROL',stage_reached=3,main_groups_per_cell=0,source_seed_replay='PASS52/52',scored_carriers=2000,original_plaintext_characters=1027000,packages_installed=0))
