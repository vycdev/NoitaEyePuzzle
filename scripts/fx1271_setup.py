"""FIXEDPTS1271: pin and replay public Noita puzzle map measurements."""
import os, sys
sys.dont_write_bytecode=True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
import subprocess, json, hashlib
ROOT=Path(__file__).resolve().parents[1]
def initialize():
    g=ROOT/'generated/fx1271'; r=ROOT/'results/fixedpts_1271_20261110'
    for p in (g/'frozen',g/'tmp',g/'cache',g/'books',r):p.mkdir(parents=True,exist_ok=True)
    (g/'.gitignore').write_text('*\n')
    paths={
    'e861f1100':['scripts/ms1269_common.py','scripts/ms1269_controls.py','scripts/ms1269_setup.py','scripts/ms1269_census.py','results/mapshape_1269_20261110/PROTOCOL.json','results/mapshape_1269_20261110/CORRECTNESS.json','results/mapshape_1269_20261110/SOURCES.json','scripts/kc1152_models.py','scripts/tc2_1165_models.py','scripts/wd1259_model.py','scripts/ws1262_common.py','scripts/rw1264_sources.py'],
    '6c56d1b48':['scripts/ec1267_common.py','scripts/ec1267_model.py','scripts/ec1267_handoff.py','scripts/ec1267_oracle.cpp','results/editcells_1267_20261110/REPAIRED_CONTRACT.json'],
    'e993ae0e5':['scripts/oc1251_common.py','scripts/oc1251_closure.py']}
    pins=[]
    for rev,pp in paths.items():
        for p in pp:
            b=subprocess.check_output(['git','show',rev+':'+p],timeout=20);assert b==(ROOT/p).read_bytes()
            (g/'frozen'/Path(p).name).write_bytes(b)
            pins.append(dict(path=p,commit=rev,sha256=hashlib.sha256(b).hexdigest(),bytes=len(b)))
    (r/'PINS.json').write_text(json.dumps(pins,indent=2)+'\n')
    # Owned copy, with historical initializers redirected to task storage.
    s=(g/'frozen/ms1269_common.py').read_text().replace('generated/ms1269','generated/fx1271').replace('results/mapshape_1269_20261110','results/fixedpts_1271_20261110').replace('2026-11-10T18:30:08+00:00','2026-11-10T19:15:12+00:00')
    s=s.replace("row=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=elapsed,**kw)","row=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=elapsed,free_bytes=shutil.disk_usage(ROOT).free,**kw)")
    s=s.replace("assert elapsed<9000,'2.5_HOUR_CAP'","assert elapsed<9000,'2.5_HOUR_CAP'\n    assert row['free_bytes']>=6*2**30,'DISK_BELOW_6_GIB'")
    s=s.replace("dt.datetime.fromisoformat('2026-11-10T19:15:12+00:00')","dt.datetime.fromisoformat(os.environ.get('FX1271_START_UTC','2026-11-10T19:15:12+00:00'))")
    (ROOT/'scripts/fx1271_common.py').write_text(s)
    cpp=(g/'frozen/ec1267_oracle.cpp').read_text().replace('ec1267_oracle','ms1269_oracle')
    (g/'oracle.cpp').write_text(cpp)
    subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(g/'oracle.cpp'),'-o',str(g/'oracle.dylib')],check=True,timeout=90,env={**os.environ,'TMPDIR':str(g/'tmp'),'CLANG_MODULE_CACHE_PATH':str(g/'cache')})

def replay():
    from fx1271_common import clock, contract, eye, explicit, pure, Native, source_dsu, census, summary, read, dump, defs, G, ROOT, R
    import fx1271_common as cm
    clock('stage0_before')
    ns=dict(vars(cm));defs(G/'frozen/ms1269_controls.py',{'load_key','corpora','source','_groups','encode','physical','validate_one','packet'},ns)
    ns['LAWS']=['L1249','W4','W6','W8','W16','C0nd'];ns['METRICS']=['fixed_per_nonzero_run','total_moved_points','longest_cycle','closed_cycles','mean_support_floor']
    # Reuse exact historical body files for exact deterministic plant replay.
    def oldcorps():
        import collections,re,unicodedata
        out=collections.defaultdict(list)
        for b in read(G/'frozen/SOURCES.json')['books']:
            p=ROOT/b['body']['path'];assert hashlib.sha256(p.read_bytes()).hexdigest()==b['body']['sha256']
            s=unicodedata.normalize('NFKD',p.read_text().lower());s=''.join(c for c in s if not unicodedata.combining(c));s=re.sub('[^a-z]+',' ',s)
            out[b['language']].append([26 if c==' ' else ord(c)-97 for c in s])
        return out
    key=ns['load_key']();cs=contract();corps=oldcorps();checks=[]
    expected=read(G/'frozen/CORRECTNESS.json')['rows'];pn=pure()
    for tag,c in cs.items():
        runs=explicit(c['original_windows'],c['best_edit_cells']);a=pn['closure'](eye(),runs,c['background'],detail=True,witness_limit=0)
        b=pn['independent'](eye(),c['original_windows'],c['background'],c['best_edit_cells'],detail=True)
        got=Native(c['original_windows'],c['background']).run(eye(),c['best_edit_cells'])
        canon=lambda r:(r['i'],r['s'],r['j'],r['t'],r['n'],sorted(map(tuple,r['arrows'])))
        assert a['survives'] and b['survives'] and sorted(map(canon,got))==sorted(map(canon,b['runs']))==sorted(map(canon,c['full_closure_runs']))
    for index,e in enumerate(expected):
        c=cs[e['tag']];q=ns['packet'](e['law'],e['language'],index,'check',c,corps,key,Native(c['original_windows'],c['background']),True)
        assert all(q[k]==e[k] for k in ('source_key_hash','metrics','validation','source_offsets'))
        checks.append(q)
    c=cs['S3'];s=summary(census(c['full_closure_runs'],source_dsu(c['original_windows'],c['background'],c['best_edit_cells'])))
    assert s['fixed_per_nonzero_run']==16/33 and s['closed_cycles']==3004
    dump('STAGE0',dict(passed=True,eye=s,plants=10,maps=sum(q['validation']['runs'] for q in checks),all_historical_hashes_metrics_offsets_match=True,checks=checks))
    clock('stage0_complete',passed=True,plants=10)
if __name__=='__main__':initialize();replay()
