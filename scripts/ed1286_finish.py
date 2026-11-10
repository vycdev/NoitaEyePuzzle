"""Compact receipts for this ciphertext-only Noita puzzle experiment."""
from ed1286_common import *

def run():
    clock('closeout_before');a=read(R/'STAGE1.json');b=read(R/'STAGE3.json');v=read(R/'REPLAY.json');assert v['passed']
    # Split the file-level bulk manifest to keep every committed receipt small.
    groups=collections.defaultdict(list)
    for p in sorted(G.rglob('*')):
        if not p.is_file() or any(s in ('tmp','cache') for s in p.relative_to(G).parts):continue
        parts=p.relative_to(G).parts
        group='SEED_OVERLAP' if parts[0]=='seed_overlap_preserved' else 'FINAL' if parts[0]=='plants' else 'OTHER'
        groups[group].append(pin(p))
    manifests=[]
    for name,files in groups.items():
        dump('BULK_'+name,dict(root='generated/ed1286',files=files,total_bytes=sum(p['bytes'] for p in files),excluded=['tmp/**','cache/**'],regeneration='REPRODUCE.md'))
        manifests.append(pin(R/f'BULK_{name}.json'))
    dump('BULK_MANIFEST',dict(groups=manifests,total_files=sum(len(x) for x in groups.values()),total_bytes=sum(p['bytes'] for files in groups.values() for p in files)))
    dump('CODE_PINS',dict(task=[pin(p) for p in sorted((ROOT/'scripts').glob('ed1286_*'))],frozen_dependencies=[pin(ROOT/f'scripts/eg1279_{s}') for s in ('common.py','priors.py','generator.py','model.py','detect.cpp','oracle.cpp')],source_audit_dependency=pin(ROOT/'scripts/rw1264_sources.py'),python=sys.version,clang=subprocess.check_output(['clang++','--version'],text=True).splitlines()[0]))
    dump('CLOSEOUT',dict(start_utc=START.isoformat(),end_utc=dt.datetime.now(dt.timezone.utc).isoformat(),charged_awake_seconds=(dt.datetime.now(dt.timezone.utc)-START).total_seconds(),limit_seconds=10800,stage1_start_utc=read(R/'PLANT_FREEZE.json')['stage1_start_utc'],credited_plants=a['rows'],uncredited_seed_overlap_plants=read(R/'SEED_ARCHIVE.json')['original_rows'],physical_roundtrips=a['roundtrips'],characters=a['roundtrips']*sum(L),pilot_powered=a['powered'],stage2=read(R/'STAGE2.json')['status'],all_children_reaped=True,max_compute_workers=1,max_processes=2,no_eye_text_decode=True,no_eye_key_fit=True,no_recovery_gate_credit=True,readable_eye_text=False,branch_optima=7156,independent_replay=v['passed']))
    clock('closeout_checkpoint',roundtrips=a['roundtrips'],bulk_files=sum(len(x) for x in groups.values()))
if __name__=='__main__':run()
