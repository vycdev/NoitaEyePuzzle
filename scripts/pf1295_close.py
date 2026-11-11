"""Independent receipt replay and conditional-stop hand-off for PHASEFIT1295."""
from pf1295_common import *
from pf1295_run import guard, GRID, label, disposition, ARMS, IX
import csv, io

guard('stage3_replay_before')
s=read(R/'STAGE1.json');assert not s['passed'] and s['outcome']=='too weak'
assert not (R/'EYE_COMPATIBILITY.json').exists()
packets=0;maximum_error=0
for b in s['batches']:
    p=b['statistics'];assert pin(ROOT/p['path'])==p;rows=np.load(ROOT/p['path'])
    assert rows.shape==(40,3)
    for p in b['sample_packets']:
        assert pin(ROOT/p['path'])==p;a=read(ROOT/p['path']);ct=a['ciphertext']
        assert encode(a['plaintext'],a['key'],a['readers'],a['moves'])==ct
        assert decode(ct,a['key'],a['readers'],a['moves'])==a['plaintext']
        i=0 if 'packet0.json' in p['path'] else 39
        err=float(max(abs(statistics(ct)[IX]-rows[i])));maximum_error=max(maximum_error,err)
        assert err<1e-10;packets+=1
rankcells=0;failed=[]
for c in s['comparisons']:
    lang,model=c['arm'].split('_');ref=np.load(G/f's1_{lang}_{model}_{c["reference_law"]}.npy')
    held=np.load(G/f's2_{lang}_{model}_{c["heldout_law"]}.npy')
    acc=0
    for x,want in zip(held,c['ranks']):
        z=np.vstack([ref,x]);z-=np.sum(z,axis=0)/len(z)
        co=sum(np.outer(v,v) for v in z)/(len(z)-1);co=.95*co+.05*np.diag(co.diagonal())
        inv=np.linalg.inv(co);d=np.array([float(v@inv@v) for v in z])
        p=sum(v>=d[-1]-1e-10 for v in d)/len(d)
        assert p==want['p'] and (p>.05)==want['accept'];acc+=p>.05;rankcells+=1
    assert acc==c['accepted'];assert c['passed']==(acc>=36 if c['own'] else 40-acc>=20)
    if not c['passed']:failed.append({k:v for k,v in c.items() if k!='ranks'})
assert len(failed)==1 and failed[0]['arm']=='fi_T' and failed[0]['accepted']==31
dump('REPLAY',dict(passed=True,physical_statistic_packets=packets,physical_characters=packets*sum(L),maximum_statistic_error=maximum_error,independent_conformal_ranks=rankcells,failed_conditions=failed,all_grid_plants_roundtripped=sum(b['plants'] for b in s['batches']),all_grid_characters=sum(b['roundtrip_characters'] for b in s['batches']),no_main_reference_generation=True,no_new_eye_compatibility_test=True))
dump('STAGE2_SKIP',dict(status='NOT_RUN_FROZEN_PILOT_STOP',reason='FI/T narrow-law heldouts accept31/40, below frozen36/40. Main requires every own/cross condition in every arm.',rule_forbids_next_stage=True,implementation='scripts/pf1295_experiment.py main is implemented and guarded',main_plants=0,eye_cell_ranks=0,C0nd_new_ranks=0,narrow_law_verdict='UNRESOLVED',replacement_plant_law='UNRESOLVED',gate_credit=0))
out=io.StringIO();writer=csv.writer(out);writer.writerow(['cell','grid_status','EN_P_eye_rank','EN_T_eye_rank','FI_P_eye_rank','FI_T_eye_rank'])
for c in GRID:writer.writerow([label(c),disposition(c),*['NOT_RUN_PILOT_STOP']*4])
writer.writerow(['C0nd','NOT_RUN_PILOT_STOP',*['NOT_RUN_PILOT_STOP']*4])
(R/'CELL_STATUS.csv').write_text(out.getvalue())
manifest=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and not any(v in p.parts for v in ('tmp','cache'))]
dump('BULK_MANIFEST',dict(files=manifest,bytes=sum(p['bytes'] for p in manifest),dependencies='Python3.12, NumPy; no added packages or native build',sources='Read-only generated/pp1293/books; hashes and URLs pinned in results/phasepos_1293_20261111/SOURCES.json',regenerate='On a clean task output directory: python scripts/pf1295_run.py (frozen protocol); commit; python scripts/pf1295_control.py stage0; commit; python scripts/pf1295_control.py pilot; python scripts/pf1295_close.py. Historical START and three-hour timers must be replaced for a separately authorized replay; retain frozen seeds, rules and code. Never overwrite the historical receipts. Main is forbidden on this failed cohort.'))
guard('stage3_replay_complete')
print(json.dumps(read(R/'REPLAY.json'),indent=2))
