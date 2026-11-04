from gr1029_common import *
clock('stage0_start')
OLD=ROOT/'results/marathon76_1025_20261104';OG=OLD/'generated'
# Include the just-fetched shared main, in addition to all lane heads.
source=Path(__file__).with_name('gr1029_common.py').read_text()
source=source[source.index('def audit('):].replace('range(1,16)','range(1,17)').replace("root=ROOT if j==1 else ROOT.with_name('NoitaEyePuzzle-lane'+str(j))","root=ROOT if j in [1,16] else ROOT.with_name('NoitaEyePuzzle-lane'+str(j))").replace("['git','rev-parse','HEAD']","['git','rev-parse','origin/main' if j==16 else 'HEAD']")
exec(compile(source,'audit1029', 'exec'))
inv=read(G/'reservation_inventory_initial.json') if (G/'reservation_inventory_initial.json').exists() else audit('initial')
prior=read(OLD/'PINS1025.json')
assets=[Path(p['path'])for p in prior['files']if not any(p['path'].endswith(x)for x in ['notes/IDEAS.md','data/research-map.json'])]
for p in prior['files']:
 if Path(p['path'])in assets:assert sha(p['path'])==p['sha256'],('changed prior pin',p)
assets += [ROOT/f'scripts/m76_1025_{s}'for s in ['grow.cpp','oracle.cpp','null.cpp','helpers.py','common.py','pilot.py','controls.py','recount.py']]
assets += [OLD/(s+'.json')for s in ['PILOT1025','PILOT_FREEZE1025','PILOT_INPUT_SEAL1025','PILOT_OUTPUT_SEAL1025','PILOT_DIAGNOSTICS_SEAL1025','CONTROLS1025','RESERVATIONS1025','BUILD1025']]
assets += [OG/'grow',OG/'oracle',ROOT/'scripts/rt1023_sources.py',ROOT/'scripts/rt1023_nulls.py']
for p in read(OLD/'PILOT_INPUT_SEAL1025.json')['inputs']:
 assert sha(p['path'])==p['sha256'];assets.append(Path(p['path']))
for r in read(OLD/'PILOT_OUTPUT_SEAL1025.json')['records']:
 p=r['call']['output'];assert sha(p['path'])==p['sha256'];assets.append(Path(p['path']))
reserved=[b for b in read(OLD/'RESERVATIONS1025.json')['new_books']if b['role']=='owner_gate_reserved']
ids={b['book']for b in reserved}
actual=[d for d in inv['book_descriptors']if d['book']in ids and 'marathon76_1025_20261104'not in d['path']]
uses=[f for f in inv['explicit_id_fields']if ids&set(f['ids'])and 'marathon76_1025_20261104'not in f['path']and f['field']!='prior_used_ids']
reflections=[]
for f in uses:
 p=Path(f['path']);z=read(p)
 assert p.name in ['RESERVATIONS1027.json','RESERVATION_AUDIT1026.json','RESERVATION_AUDIT1028.json'],('unexplained inherited use',p)
 # These fields are the union of previously reserved IDs, not newly planted sources.
 assert not any(d['book'] in ids and d['path']==f['path'] for d in inv['book_descriptors'])
 reflections.append(dict(path=f['path'],field=f['field'],intersection=sorted(ids&set(f['ids'])),metadata=pin(p),reason='Inherited inventory of prior reservations; actual source book descriptors are disjoint.1027 explicitly documents recursive inherited used_ids;1026/1028 are whole-lane reservation audits.'))
assert not actual,('reserved source actually reused',actual)
uses=[]
for b in reserved:
 p=OG/f"books/A{b['A']}_{b['book']}.txt";assert sha(p)==b['normalized_sha256'];assets.append(p)
write(R/'RESERVATIONS1029.json',dict(status='FROZEN_RESERVED_NOT_PLANTED',new_books=reserved,reserved_or_used_book_ids=sorted(ids),reuse_authorized='1025 eight reserved never-planted books; no new draw yet',source_audit_files=len(inv['files']),explicit_id_fields=len(inv['explicit_id_fields']),foreign_actual_descriptors=actual,foreign_reservations_or_used_ids=uses,inherited_reflections=reflections,inventory=pin(G/'reservation_inventory_initial.json'),seeds='1029xxxxxx; Eye-null1029900000+4*j+i'))
frame=read(ROOT/'results/eye_framing_redteam_959_20261103/FRAMING_RESULT.json')
write(R/'PINS1029.json',dict(start_utc=START.isoformat(),files=[pin(p)for p in dict.fromkeys(assets)],framing_metadata_only_expected_hash=read(OLD/'EYE_RUN1025.json'),framing_metadata=pin(ROOT/'results/eye_framing_redteam_959_20261103/FRAMING_RESULT.json'),eye_packet_policy='Expected 959 hash from committed metadata only; no Eye packet access until new gate passes',inventory=pin(G/'reservation_inventory_initial.json'),source_audit_files=len(inv['files']),explicit_id_fields=len(inv['explicit_id_fields']),heads=inv['roots'],numerical_workers=1,limits=dict(awake_hours=4,charged_machine_minutes=210,closeout_reserved_minutes=20),owned_paths=['scripts/gr1029_*','results/grow2_1029_20261104/','notes/GROW_ENGINE_20261104.md','notes/IDEAS.md','README.md','data/research-map.json','notes/pending/*_IDEAS_ROWS.md fold/delete'],excluded='jl964 paths/job copy/longjob; cg1027 and sf1028 write paths; private fixture; scratch; Eye payload'))
assert not any(p.get('missing')for p in read(R/'PINS1029.json')['files'])
clock('stage0_complete',metadata_files=len(inv['files']),id_fields=len(inv['explicit_id_fields']),reserved_books=sorted(ids))
