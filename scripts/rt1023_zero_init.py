"""Pre-fresh initialization hardening, with exact sealed replay checks."""
from rt1023_common import *
from rt1023_run import *
import shutil
checkpoint('zero_initialization_control_start')
assert (OUT/'EXPOSED_OUTPUT_SEAL1023.json').exists()
shutil.copy2(GEN/'engine',GEN/'engine_v1')
old=subprocess.check_output(['git','show','HEAD:scripts/rt1023_engine.cpp'],cwd=ROOT)
(GEN/'engine_v1.cpp').write_bytes(old)
subprocess.run(['clang++','-std=c++17','-O3','scripts/rt1023_engine.cpp','-o',str(GEN/'engine_v2')],cwd=ROOT,check=True)
shutil.copy2(GEN/'engine_v2',GEN/'engine')
records=[]
for i in range(12):
    old=read(GEN/f'SEAL_tiny_{i:02}.json')
    # Decode our already-frozen serialization without relying on original control code.
    from rt1023_recount_parser import parse_ours
    d=parse_ours(old['input']['path']);rows,new=run(f'zero_tiny_{i:02}',d,cap=30,limit=0,enum=True)
    prior=[json.loads(l) for l in Path(old['output']['path']).read_text().splitlines()]
    keyset=lambda rr:{(tuple(r['keyword']),tuple(r['q'])) for r in rr if r['type']=='witness'}
    assert keyset(rows)==keyset(prior) and new['status']=='COMPLETE' and new['nodes']==old['nodes']
    records.append({'name':new['name'],'same_complete_set':True,'same_nodes':True})
for a,i in [(27,0),(27,2),(30,0)]:
    d=read(HIST/f'generated/inputs/gate_A{a}_p{i}_plant.json');old=read(GEN/f'SEAL_exposed_A{a}_{i}.json')
    rows,new=run(f'zero_exposed_A{a}_{i}',d)
    prior=[json.loads(l) for l in Path(old['output']['path']).read_text().splitlines()]
    w=next(r for r in rows if r['type']=='witness');v=next(r for r in prior if r['type']=='witness')
    assert w['keyword']==v['keyword'] and w['q']==v['q'] and w['nodes']==v['nodes']
    records.append({'name':new['name'],'same_key':True,'same_nodes':True})
write(OUT/'FRESH_BUILD_SUPPLEMENT1023.json',{'status':'FROZEN_BEFORE_GENERATION','reason':'Zero-initialize root state, including not-yet-used rolling-history cells. No action, ranking, propagation, discrepancy or selection change. Earlier scores queried only initialized history, and exact replays agree.','old_binary':pin(GEN/'engine_v1'),'new_binary':pin(GEN/'engine'),'source':pin(ROOT/'scripts/rt1023_engine.cpp'),'fresh_driver':pin(ROOT/'scripts/rt1023_fresh.py'),'controls':records,'complete_sets':12,'exposed_keys_and_node_counts':3,'search_freeze':pin(OUT/'SEARCH_FREEZE1023.json'),'fresh_freeze':pin(OUT/'FRESH_FREEZE1023.json')})
checkpoint('zero_initialization_control_complete',complete_sets=12,exact_replays=3)
