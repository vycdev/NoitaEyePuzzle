"""Repair the discovery source mask against its exact 404-tie contract."""
from ef1247_run import *
import shutil
def run():
    assert COHORT=='prose'
    checkpoint('discovery_contract_repair_before')
    old=G/'legacy419';old.mkdir(exist_ok=True)
    pins=[]
    for p in sorted(R.glob('*.json')):
        q=old/p.name
        assert not q.exists()
        shutil.copyfile(p,q);pins.append(pin(str(q.relative_to(ROOT))))
    for name in ['pilot_rows.json','C0_rows.json']:
        p=G/name;shutil.copyfile(p,old/name)
        pins.append(pin(str((old/name).relative_to(ROOT))))
    dump('DISCOVERY_MASK_REPAIR',dict(status='Exact-rank precheck caught a source adapter error before final continuation/hand-off',
        old='109 opening +47 extra same-clock ties +263 copy =419; all-body equality was broader than1242 all-triple mask',
        new='109 opening +17 original-mask +15 exact extra-mask-basis +263 copy =404. Exact pinned basis is used, not inferred all-body equality.',
        preserved_old_artifacts=pins,scope='Only D1242 controls regenerated, using the same source/key seeds with corrected ties; original S3 rows retained byte-equivalently. Same corpus and extraction, no metric-dependent seed/source rejection. Old419 controls are not final evidence.'))
    for name in ['pilot_rows.json','C0_rows.json']:
        rows=json.loads((G/name).read_text());out=[]
        for r in rows:
            out.append(controls_one(r['selection'],r['kind'],r['seed'],r['noise']) if r['selection']=='D1242' else r)
        write(G/name,out);print('repaired',name,len(out),flush=True)
    aggregate_pilot(json.loads((G/'pilot_rows.json').read_text()))
    eyes(200,json.loads((G/'C0_rows.json').read_text()))
    checkpoint('discovery_contract_repair_complete')
if __name__=='__main__':run()
