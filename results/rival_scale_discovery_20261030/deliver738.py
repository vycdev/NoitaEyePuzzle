"""Deterministic delivery/rebuild; no experiments or extra solver calls."""
from core738 import *
from run738 import PYTHON
import subprocess,shutil
def receipt(name,x):
    # Delivery temporary writes obey the requested ignored-temp location.
    target=ROOT/name;tmp=ROOT/'generated/tmp'/('delivery_'+name.replace('/','_')+'.tmp')
    tmp.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n');tmp.replace(target)
def main():
    clock('delivery_before');assert read('VALIDATION.json')['status']=='PASS'
    assert all(x['status']=='DONE' for x in read('CONTROL_CHECKLIST.json')['items'])
    assert read('STAGE4.json')['label']=='NOT_RUN'
    for sub,want in read('PROTOCOL.json')['pins'].items():assert digest(ROOT/sub)==want,sub
    # Rebuild the frozen tables after compact storage projection.
    tabledir=ROOT/'generated/delivery_tables';tabledir.mkdir(exist_ok=False)
    subprocess.run([PYTHON,'-B',str(ROOT/'tables738.py'),str(tabledir)],check=True)
    assert canonical(json.loads((ROOT/'TABLES.json').read_text()))==canonical(json.loads((tabledir/'TABLES.json').read_text()))
    assert (ROOT/'TABLES.md').read_bytes()==(tabledir/'TABLES.md').read_bytes()
    dirs=[ROOT/'generated/delivery_report',ROOT/'generated/report_rebuild_empty']
    for d in dirs:
        d.mkdir(exist_ok=False);assert not list(d.iterdir())
        subprocess.run([PYTHON,'-B',str(ROOT/'write738.py'),str(d)],check=True)
    for name in ('REPORT_DATA.json','REPORT.md','PENDING.md'):
        assert (dirs[0]/name).read_bytes()==(dirs[1]/name).read_bytes(),name
    notes=ROOT.parents[1]/'notes';pending=notes/'pending';pending.mkdir(exist_ok=True)
    shutil.copyfile(dirs[0]/'REPORT.md',notes/'RIVAL_SCALE_DISCOVERY_20261030.md')
    shutil.copyfile(dirs[0]/'PENDING.md',pending/'step738_IDEAS_ROWS.md')
    # Preserve earlier owned rendering drafts without committing duplicates.
    drafts=ROOT/'generated/prior_delivery_draft';drafts.mkdir(exist_ok=True)
    for name in ('REPORT.md','PENDING.md','REPORT_DATA.json'):
        if (ROOT/name).exists():shutil.move(ROOT/name,drafts/name)
    shutil.copyfile(dirs[0]/'REPORT_DATA.json',ROOT/'REPORT_DATA.json')
    receipt('REPORT_REBUILD.json',dict(status='PASS',initially_empty_destinations=[str(d.relative_to(ROOT)) for d in dirs],
        canonical_JSON_equal=True,Markdown_bytes_equal=True,pending_bytes_equal=True,
        report_sha256=digest(notes/'RIVAL_SCALE_DISCOVERY_20261030.md'),pending_sha256=digest(pending/'step738_IDEAS_ROWS.md')))
    leftover=[str(p.relative_to(ROOT)) for p in ROOT.rglob('*.tmp') if p.is_file()]
    assert not leftover,leftover
    receipt('EXECUTION_SCOPE.json',dict(status='COMPLETE_WITH_DOCUMENTED_STORAGE_DISCOVERY_DEVIATIONS',
        deviations=[dict(issue='Early filename-returning content discovery over notes was broader than named-path discovery',scope='No running735/737 result content returned or opened; subsequent named paths only'),
            dict(issue='Atomic JSON replacement files were adjacent to owned receipts instead of in generated/',scope='All remained repository-local and none remain; delivery replacements use generated/tmp'),
            dict(issue='Aggregate toy index initially exceeded1MiB',scope='Full original preserved in generated/; exact compact projection and minification before staging')],
        frozen_scientific_pins_unchanged=True,own_helpers_complete=True,no_Eye_read_hash_fit=True,no_gate=True,scoreboard_weight=0))
    manifest=[]
    for p in sorted((ROOT/'generated').rglob('*')):
        if p.is_file():manifest.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=digest(p)))
    receipt('GENERATED_MANIFEST.json',dict(files=manifest,total_bytes=sum(r['bytes'] for r in manifest)))
    receipt('DELIVERY_CHECKS.json',dict(status='READY_FOR_STAGING',tables_canonical_rebuild=True,report_canonical_rebuild=True,
        frozen_pins_unchanged=True,owned_paths=['results/rival_scale_discovery_20261030/','notes/RIVAL_SCALE_DISCOVERY_20261030.md','notes/pending/step738_IDEAS_ROWS.md'],
        no_shared_ledger_or_map_edit=True,no_research_map_build=True,checkpoint=clock('delivery_ready_for_git')))
    print('DELIVERY READY',len(manifest),'bulk files',sum(r['bytes'] for r in manifest),'bytes',flush=True)
if __name__=='__main__':main()
