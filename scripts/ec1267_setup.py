from ec1267_common import *

def run():
    clock('stage0_before')
    paths=['results/overlap_1251_20261110/'+n+'.json' for n in ('REBUILT_CONTRACT','WINDOWS')]+['scripts/'+n for n in ('oc1251_common.py','oc1251_closure.py','cr1257_common.py','cr1257_solver.py','cr1257_sat.py','cr1257_oracle.cpp','cr1257_cells.py')]+['results/commute_release_1257_20261110/CELL_LIFTS.json','data/derived/messages.json']
    pins=[pin(ROOT/p) for p in paths]
    for p in pins:
        if 'cr1257' in p['path'] or 'CELL_LIFTS' in p['path']:
            data=subprocess.check_output(['git','show','8e6478134:'+p['path']]);assert hashlib.sha256(data).hexdigest()==p['sha256']
        if 'oc1251' in p['path'] or 'overlap_1251' in p['path']:
            data=subprocess.check_output(['git','show','e993ae0e5:'+p['path']]);assert hashlib.sha256(data).hexdigest()==p['sha256']
    for p in ('oc1251_common.py','oc1251_closure.py'):
        shutil.copyfile(ROOT/'scripts'/p,G/'frozen'/p)
    cpp=(ROOT/'scripts/cr1257_oracle.cpp').read_text().replace('cr1257_oracle','ec1267_oracle')
    (ROOT/'scripts/ec1267_oracle.cpp').write_text(cpp)
    subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib','scripts/ec1267_oracle.cpp','-o',str(G/'oracle.dylib')],check=True)
    from ec1267_model import Instance
    ns=dict(globals());defs(G/'frozen/oc1251_common.py',{'DSU','pos','source_partition','implied_runs'},ns);defs(G/'frozen/oc1251_closure.py',{'closure'},ns)
    ws,c=geometry(); ct=eye(); rows=[]
    for lift in read(ROOT/'results/commute_release_1257_20261110/CELL_LIFTS.json')['rows']:
        tag=lift['tag'];ww=ws[:18 if tag=='S3' else 29];base=c[tag]['background'];cells=lift['physical_punctures']
        inst=Instance(ct,ww,base);a=inst.oracle(cells);runs=inst.explicit_runs(cells)
        b=ns['closure'](ct,runs,base,detail=True,witness_limit=0);d=independent(ct,ww,base,cells)
        assert a['close'] and not a['cores'] and b['survives'] and d['survives'],'STAGE0_WITNESS_MISMATCH_STOP'
        rows.append(dict(tag=tag,edits=cells,native_survives=a['close'],closure1251_colliding_rows=len(b['row_conflicts']),independent_colliding_rows=d['colliding_rows'],removed_window_cells=len(inst.removed(cells))))
    dump('PINS',dict(start_utc=START.isoformat(),pins=pins,owned=['scripts/ec1267_*','generated/ec1267','results/editcells_1267_20261110','notes/EDITCELLS_20261110.md','notes/pending/step1267_IDEAS_ROWS.md','notes/EYE_FACTS.md'],background_policy='Fixed background edges always remain, including at edited coordinates. Any physical endpoint inside a candidate window is eligible. Edits release every incident candidate-window equality; no plaintext inequality or key existence is inferred.',U_geometry='29 union windows, not the 25-window discovery subset',prior_exposure='All nine public puzzle messages and old copy constraints exposed. Necessary closure only, no decoder or Eye key fit.'))
    dump('STAGE0',dict(rows=rows,all_passed=True));clock('stage0_complete',rows=rows)
if __name__=='__main__':run()
