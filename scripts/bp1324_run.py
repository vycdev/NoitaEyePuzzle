"""BEAMPOLISH1324 stage0 and frozen saved-key diagnosis/polish."""
from bp1324_common import *

SPECS=[dict(tag='en_a1',language='en',correct=778,names=32,moves=13),
       dict(tag='en_a2',language='en',correct=790,names=34,moves=15),
       dict(tag='fi_control',language='fi',correct=1027,names=43,moves=20)]

def stage0():
    background();clock('stage0_before',True)
    dump('START',dict(start_utc=START.isoformat(),hard_limit_seconds=LIMIT,
         initial_free_bytes=49200000*1024,initial_free_GiB=49200000/1024**2,
         workers=2,awake_clock='UTC elapsed, conservatively including all wrapper/closeout time; nonsleeping Mac',
         synthetic_only=True,owned=['scripts/bp1324_*','generated/bp1324/','results/beampolish_1324_20261116/','notes/BEAMPOLISH_20261116.md','notes/IDEAS.md','notes/pending/*_IDEAS_ROWS.md','README.md','research-map outputs'],
         inputs=['lane3/generated/ip1319/{inputs,answers}/p43_{en,fi}_75.json','lane3/generated/ip1319/outputs/{en_a1,en_a2,fi_control}.json','lane3/generated/tt1315/outputs/en_seed1_best.json','generated/mf1322/lm_{en,fi}.{bin,npz}','scripts/mf1322_beam.cpp','named inherited model/replay/smoother/native scripts','named historical reports/receipts','ledger/map/pending'],
         discovery_correction='Initial filename-only discovery inadvertently listed results recursively before narrowing to exact task paths; no discovered unrelated result content or prohibited input was read or hashed.',
         prohibited=['Eye input read/hash/fit','private fixture','other-clone writes','as1325/assignround_1325','tc1326/tccollect_1326','long-job clones','external posts','unrelated-process intervention']))
    pins=[]
    for lang in ('en','fi'):
        for role in ('inputs','answers'):
            src=LANE3/f'generated/ip1319/{role}/p43_{lang}_75.json'
            dst=G/role/src.name;shutil.copyfile(src,dst);pins.append(pin(src))
        for suffix in ('bin','npz'):
            src=ROOT/f'generated/mf1322/lm_{lang}.{suffix}'
            shutil.copyfile(src,G/src.name);pins.append(pin(src))
    for spec in SPECS:
        tag=spec['tag'];src=LANE3/f'generated/ip1319/outputs/{tag}.json'
        seal=read(ROOT/f'results/idprior_1319_20261111/SEAL_{tag}.json')['output']
        assert pin(src)['sha256']==seal['sha256']
        shutil.copyfile(src,G/f'inherited/{tag}.json');pins.append(pin(src))
    src=LANE3/'generated/tt1315/outputs/en_seed1_best.json'
    assert pin(src)['sha256']==read(ROOT/'results/tctime43_1315_20261111/en_seed1_TRAJECTORY.json')['selected']['sha256']
    shutil.copyfile(src,G/'inherited/en1315.json');pins.append(pin(src))
    original=(ROOT/'scripts/mf1322_beam.cpp').read_text()
    ours=original.replace('array<uint8_t,32>','array<uint8_t,64>').replace('array<int8_t,32>','array<int8_t,64>').replace('n<=32','n<=64')
    assert ours!=original
    (G/'beam.cpp').write_text(ours)
    call(['clang++','-O3','-std=c++17',G/'beam.cpp','-o',G/'beam'],'compile_beam',120)
    call(['clang++','-O3','-std=c++17',ROOT/'scripts/tq1283_search.cpp','-o',G/'search'],'compile_search',120)
    tables();roundtrips=[];ceilings=[];replays=[]
    for lang in ('en','fi'):
        p=read(G/f'inputs/p43_{lang}_75.json');a=read(G/f'answers/p43_{lang}_75.json')
        assert p['n']==43 and p['a']==27 and sum(x is not None for cr in p['crib'] for x in cr)==766
        assert physical(a['plaintext'],a['key'],43)==p['ciphertext']
        out=native(p,a['key'],'roundtrip_'+lang);mt=metrics(p,a,out)
        assert mt['correct']==1027 and mt['certificate'];roundtrips.append(dict(language=lang,**mt))
        ceiling=beam(p,a['key'],'ceiling_'+lang);mt=metrics(p,a,ceiling)
        ceilings.append(dict(language=lang,depth=ceiling['depth'],wall_seconds=ceiling['wall_seconds'],**mt))
        dump('CEILING',dict(rows=ceilings))
    p=read(G/'inputs/p43_en_75.json');a=read(G/'answers/p43_en_75.json')
    old=read(G/'inherited/en1315.json');pr=replay(p,old['key'])
    for f in ('plaintext','reader_hits','crib_hits'):assert old[f]==pr[f]
    for f in ('objective','lm'):assert abs(old[f]-pr[f])<1e-7
    mt=metrics(p,a,old);assert mt['correct']==791 and mt['names']==30 and mt['moves']==10
    # Replay only: no historical annealing is rerun.
    replays.append(dict(tag='1315_en_seed1_best',**mt))
    for s in SPECS:
        p=read(G/f'inputs/p43_{s["language"]}_75.json');a=read(G/f'answers/p43_{s["language"]}_75.json');o=read(G/f'inherited/{s["tag"]}.json')
        pr=replay(p,o['key']);mt=metrics(p,a,o)
        for f in ('plaintext','reader_hits','crib_hits'):assert o[f]==pr[f]
        for f in ('objective','lm'):assert abs(o[f]-pr[f])<1e-7
        for f in ('correct','names','moves'):assert mt[f]==s[f]
        replays.append(dict(tag=s['tag'],**mt))
    passed=all(r['success'] for r in ceilings)
    dump('STAGE0',dict(status='PASS' if passed else 'BEAM_DOES_NOT_SCALE_TO43',
         pins=pins,beam_change='Only arrays32->64 and n<=32->64; original beam algorithm unchanged',
         roundtrips=roundtrips,ceilings=ceilings,saved_replays=replays,
         beam_source=pin(G/'beam.cpp'),native_source=pin(ROOT/'scripts/tq1283_search.cpp')))
    checkpoint('stage0',passed=passed)

def settings():
    return dict(width=256,fixed_moves_decode_only=True,beam_call_limit_seconds=300,
        smoother_seconds=60,smoother_max_iterations=240,alternations=3,
        polish_cap_seconds=600,seed=1324001,
        supplied_text='766 per-message prefix letters; never fill suffix from answers',
        names='discard all saved names; beam first-use injective bindings; unknown-name completion ascending as1322',
        move_update='unchanged1254 fixed-name prefix smoother, inverse naming adapter, then unchanged1283 exhaustive L1249 per-letter rounding; names held fixed',
        selection='retain original or legal full beam candidates by certificate first, then unchanged native objective (LM for certificate ties); report raw beam prefixes separately',
        early_stop='stop alternations on certified >=1007? No truth-based stopping: stop only on a complete certified beam; FI gets the same rule',
        matched_control='unchanged1283 native annealer, same saved key, same actual polish wall seconds, seed1324001; no new initialization',
        pass_rule='at least1 EN certified>=1007, or polish correct minus matched control correct>=100 on both EN keys; FI must retain exact certificate',
        stage2='only after stage1 pass; separately freeze1200s annealer plus<=600s polish, four fresh alias-checked plants2EN2FI and shuffled-text null before generation; no actual Eye run')

def choose(a,b):
    if a['certificate']!=b['certificate']:return b if b['certificate'] else a
    f='lm' if a['certificate'] else 'objective'
    return b if b[f]>a[f] else a

def polish(spec):
    clock('stage1_'+spec['tag']+'_before',True);tables()
    tag=spec['tag'];p=read(G/f'inputs/p43_{spec["language"]}_75.json')
    a=read(G/f'answers/p43_{spec["language"]}_75.json');old=read(G/f'inherited/{tag}.json')
    begin=time.monotonic();best=old;key=old['key'];steps=[]
    for iteration in range(4):
        assert time.monotonic()-begin<600
        out=beam(p,key,f'{tag}_beam{iteration}');mt=metrics(p,a,out)
        steps.append(dict(iteration=iteration,depth=out['depth'],complete=out['complete'],
                          beam=mt,conflict=conflict(p,out)))
        if out['complete']:
            assert mt['certificate']
            candidate=native(p,out['key'],f'{tag}_beam{iteration}_eval')
            best=choose(best,candidate)
            # Complete legal decoding is the truth-independent early stop.
            break
        if iteration==3:break
        kp=G/f'outputs/{tag}_names{iteration}.json';write(kp,out['key'])
        op=G/f'outputs/{tag}_rounded{iteration}.json'
        call([PY,'-B',ROOT/'scripts/bp1324_round.py',G/f'inputs/p43_{spec["language"]}_75.json',kp,op,60,1324001+iteration],f'{tag}_round{iteration}',95)
        dump('SEAL_'+tag+'_round'+str(iteration),dict(output=pin(op),sealed_utc=utc()))
        key=read(op)['key'];steps[-1]['rounded_counts']=counts(key,a)
        # A rounded legal key may itself decode; use the inherited objective only.
        candidate=native(p,key,f'{tag}_rounded{iteration}_eval')
        best=choose(best,candidate)
    elapsed=time.monotonic()-begin;assert elapsed<600
    write(G/f'outputs/{tag}_polished.json',best)
    dump('SEAL_'+tag+'_polished',dict(output=pin(G/f'outputs/{tag}_polished.json'),sealed_utc=utc()))
    control=native(p,old['key'],tag+'_matched',elapsed)
    # Continued search retains its input, as does the frozen polish selector.
    control=choose(old,control)
    write(G/f'outputs/{tag}_control_selected.json',control)
    row=dict(tag=tag,language=spec['language'],initial=metrics(p,a,old),
             polish=metrics(p,a,best),control=metrics(p,a,control),
             polish_wall_seconds=elapsed,control_native_budget_seconds=elapsed,
             control_wall_seconds=read(G/f'outputs/{tag}_matched.json')['seconds'],steps=steps)
    row['gain_over_control']=row['polish']['correct']-row['control']['correct']
    dump('CASE_'+tag,row);checkpoint('stage1_'+tag,polish=row['polish']['correct'],control=row['control']['correct'])
    return row

def stage1():
    background();clock('stage1_before')
    assert read(R/'STAGE0.json')['status']=='PASS'
    import numpy as np
    rounding_checks=[]
    for lang in ('en','fi'):
        a=read(G/f'answers/p43_{lang}_75.json');key=a['key'];n=43
        Q=np.eye(n)[inverse(key['q'])];T=np.eye(n)[np.asarray(key['T'])]
        soft=G/f'outputs/roundcheck_{lang}.txt';warm=soft.with_suffix('.warm')
        soft.write_text(' '.join(map(str,[n,27,*readers(n),*Q.ravel(),*T.ravel()]))+'\n')
        call([G/'search','--round',soft,warm],'roundcheck_'+lang,30)
        assert warmkey(warm)==key
        rounding_checks.append(dict(language=lang,exact_key=True,inverse_adapter=True))
    dump('ROUNDING_CHECKS',dict(status='PASS',rows=rounding_checks))
    dump('CALIBRATION_PROTOCOL',dict(frozen_utc=utc(),settings=settings(),calibration_key='en_a1',
         specs=SPECS,synthetic_reused_development=True,owner_gate_credit=0))
    rows=[polish(SPECS[0])]
    # No parameter changes after this calibration key; freeze before other cases.
    dump('PROTOCOL',dict(frozen_utc=utc(),settings=settings(),calibration='en_a1',
         calibrated_without_changes=True,calibration_receipt=pin(R/'CASE_en_a1.json'),specs=SPECS,
         code=[pin(ROOT/('scripts/'+s)) for s in ('bp1324_common.py','bp1324_round.py','bp1324_run.py','rx1254_soft.py','tq1283_search.cpp','mf1322_beam.cpp')]))
    checkpoint('stage1_frozen')
    for spec in SPECS[1:]:rows.append(polish(spec))
    en=rows[:2];fi=rows[2]
    success=(any(r['polish']['success'] for r in en) or all(r['gain_over_control']>=100 for r in en)) and fi['polish']['correct']==1027 and fi['polish']['certificate']
    dump('STAGE1',dict(status='PASS' if success else 'FAIL',rows=rows,success=success,
         stage2='ADMITTED_PENDING_FREEZE' if success else 'SKIPPED_RULE',
         fresh_cases=0,nulls=0,owner_gate_credit=0,Eye_access=False))
    checkpoint('stage1_complete',success=success)

if __name__=='__main__':globals()[sys.argv[1]]()
