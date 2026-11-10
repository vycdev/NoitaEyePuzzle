from ms1269_common import *

def run():
    clock('stage0_before');pins=[]
    paths={
        '6c56d1b48':['scripts/ec1267_common.py','scripts/ec1267_model.py','scripts/ec1267_handoff.py','scripts/ec1267_oracle.cpp','results/editcells_1267_20261110/REPAIRED_CONTRACT.json'],
        'e993ae0e5':['scripts/oc1251_common.py','scripts/oc1251_closure.py']}
    for rev,ps in paths.items():
        for p in ps:
            b=subprocess.check_output(['git','show',rev+':'+p]);assert b==(ROOT/p).read_bytes()
            x=pin(ROOT/p);x.update(commit=rev,blob=subprocess.check_output(['git','rev-parse',rev+':'+p],text=True).strip());pins.append(x)
            if p.startswith('scripts/'):(G/'frozen'/Path(p).name).write_bytes(b)
    cpp=(G/'frozen/ec1267_oracle.cpp').read_text().replace('ec1267_oracle','ms1269_oracle')
    (G/'oracle.cpp').write_text(cpp)
    subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(G/'oracle.cpp'),'-o',str(G/'oracle.dylib')],check=True)
    rows=[];ns=pure()
    for tag,c in contract().items():
        runs=explicit(c['original_windows'],c['best_edit_cells'])
        original=ns['closure'](eye(),runs,c['background'],detail=True,witness_limit=0)
        ind=ns['independent'](eye(),c['original_windows'],c['background'],c['best_edit_cells'],detail=True)
        got=Native(c['original_windows'],c['background']).run(eye(),c['best_edit_cells'])
        key=lambda r:(r['i'],r['s'],r['j'],r['t'],r['n'],sorted(map(tuple,r['arrows'])))
        assert original['survives'] and ind['survives']
        assert sorted(map(key,got))==sorted(map(key,ind['runs']))==sorted(map(key,c['full_closure_runs']))
        rows.append(dict(tag=tag,edits=c['best_edit_cells'],original1251_colliding_rows=len(original['row_conflicts']),independent_colliding_rows=ind['colliding_rows'],explicit_runs=len(runs),implied_runs=len(got),all_maps_match=True))
    dump('PINS',dict(pins=pins,start_utc=START.isoformat(),workers=1,eye_decoder_calls=0,eye_key_fits=0))
    dump('STAGE0',dict(rows=rows,passed=True,novelty='Facts24/34 and1247 contain old-contract shape censuses and full-move support controls. No repaired940-branch census or L1249/W4/W6/W8/W16 matched shape pilot found in EYE_FACTS/research-map; returns37-39 not repeated.',searched=[pin(ROOT/'notes/EYE_FACTS.md'),pin(ROOT/'data/research-map.json')]))
    clock('stage0_complete',passed=True)
if __name__=='__main__':run()
