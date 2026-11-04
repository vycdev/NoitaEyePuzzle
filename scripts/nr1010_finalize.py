"""Compact original pins, generated inventory and conservative task accounting."""
from nr1010_common import *

def run():
    clock('STAGE4_CERTIFICATE_AND_CLOSEOUT_BEGIN')
    assert read(OUT/'RECOUNT1010.json')['pass']
    records=[]
    build=read(ROOT/'results'/HIST['1004']/'BUILD1004.json')
    for relative,expected in build.items():
        p=LANE3/relative;assert sha(p)==expected,relative
        records.append({'path':str(p),'sha256':expected,'type':'original consumer/library/action binary'})
    for step in [1002,1004]:
        meta=read(ROOT/'results'/HIST[str(step)]/f'MENU{step}.json')
        for arm in meta['arms']+meta.get('fallbacks',[]):
            name=arm.get('arm',f"A{arm['A']}");p=hist(step,f'menu_{name}.json')
            assert sha(p)==arm['menu_sha256'],p
            records.append({'path':str(p),'sha256':sha(p),'type':'frozen original menu'})
    pin_record=ROOT/'results'/HIST['1002']/'PROPOSALS1002.json'
    write(OUT/'ORIGINAL_PINS1010.json',{'files':records,'source_pin_record':str(pin_record),
       'source_pin_record_sha256':sha(pin_record),'source_pin_record_commit':subprocess.check_output(['git','log','-1','--format=%H','--',str(pin_record.relative_to(ROOT))],cwd=ROOT,text=True).strip(),
       'long_job_copy_read':False,'new1417_component_scope':'same original A4/A27 engine, table, shape, caps, R1 normalization/start rule and frozen remaining ranks'})
    full=[]
    for p in sorted(GEN.rglob('*')):
        if p.is_file() and p.name!='GENERATED_MANIFEST_FULL1010.json':
            full.append({'path':str(p.relative_to(OUT)),'bytes':p.stat().st_size,'sha256':sha(p)})
    manifest=GEN/'GENERATED_MANIFEST_FULL1010.json';write(manifest,full)
    write(OUT/'GENERATED_MANIFEST1010.json',{'files':len(full),'bytes':sum(r['bytes'] for r in full),
       'full_manifest_path':str(manifest.relative_to(OUT)),'full_manifest_sha256':sha(manifest),
       'regeneration':'scripts/nr1010_reproduce.sh (synthetic/source replay); add --with-eye for the explicitly requested historical Eye replay',
       'dependencies':'Python3.12 standard library and clang++; original allowlisted lane3 inputs; no downloads or installation'})
    now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds()
    assert elapsed<12600 and 2*elapsed<12600
    write(OUT/'ACCOUNT1010.json',{'start_utc':START.isoformat(),'checkpoint_utc':now.isoformat(),'awake_seconds':elapsed,
       'awake_minutes':elapsed/60,'conservative_machine_minutes':2*elapsed/60,
       'method':'Charge every elapsed UTC second twice, including planning, interrupted work, all overlap and closeout; this upper-bounds two active numerical worker slots.',
       'awake_cap_minutes':210,'machine_cap_minutes':210,'closeout_reserved_machine_minutes':20,
       'workers_max_active':2,'all_numerical_helpers_finished':True,'clock_or_power_logs_read':False})
    clock('STAGE4_CERTIFICATE_READY',original_files=len(records),generated_files=len(full),awake_minutes=elapsed/60,machine_upper_minutes=elapsed/30)

if __name__=='__main__':run()
