"""Frozen fresh development/rung orchestration, separate from input-only solver."""
import json,random,time
from common import ROOT,REPO,save,clock,digest
from experiment316 import plant,run,seal
from verify316 import grade
from analyze316 import analyze,digest_text

def freeze(name,tags,seeds,gate,stage_seconds):
    config=json.loads((ROOT/'V3_PROTOCOL.json').read_text())
    protocol=dict(tags=tags,seeds=seeds,solver=config,native_cap_per_seed=60,max_seeds=4,
        whole_case_seconds=330,stage_seconds=stage_seconds,gate=gate,
        source='unchanged142/157/197, N9 scale4 L476, all9 resets',
        null_rule='any complete legal exact-re-encrypting positive-exact-source witness within frozen cap; no fitted threshold',
        accuracy='one global anonymous letter permutation; radius floor(L/50)=9; two full legal key/text witnesses certify all residual positions',
        owner_gate_credit=0,Eye_run=False,checkpoint=clock(name+'_before_draw'))
    save(name+'_PROTOCOL.json',protocol)
    files=['solver316.py','solver_single316.py','pool316.py','search316.cpp','solver289.py','solver270.py','common.py','V3_PROTOCOL.json','campaign316.py','analyze316.py','verify316.py','experiment316.py',name+'_PROTOCOL.json']
    historical=['../full_partition_scaling_20261029/'+x for x in ['source_probability.py','source_bounds.py','prefix.py','posterior.py','likelihood_signature.py']]+['../differential_crib_solver_20261029/model.py']
    save(name+'_FREEZE.json',dict(pins={x:digest(ROOT/x) for x in files+historical},checkpoint=clock(name+'_code_sealed')))

def classify(tag,result):
    reps=[json.loads((ROOT/f'generated/solver/{stem}.output.json').read_text()) for stem in result.get('replicate_stems',[])]
    for stem,expected in result.get('replicate_seals',{}).items():assert digest(ROOT/f'generated/solver/{stem}.output.json')==expected
    if not reps:return dict(tag=tag,classification='NOISE',reason='Pipeline timed out; no certified selection')
    out=analyze(tag,reps)
    selected=tuple(x for b in result['selected_text'] or [] for x in b)
    assert not selected or digest_text(selected)==out['pooled_selected_center_sha256']
    return out

def development():
    before=time.monotonic();clock('stage3_before')
    assert json.loads((ROOT/'VALIDATION.json').read_text())['status']=='PASS'
    tags=list(range(316200000,316200008));seeds=list(range(316210000,316210008))
    freeze('DEVELOPMENT',tags,seeds,'>=6/8 at98% with full physical/equivalence certificates; <=1 failing packet classified DISCOVERY/NOISE/UNRESOLVED (unresolved conservatively counts)',3000)
    for tag in tags:plant(9,tag)
    seal('DEVELOPMENT_INPUT_SEAL',[ROOT/f'generated/solver/packet{t}.input.json' for t in tags])
    for tag,seed in zip(tags,seeds):
        assert time.monotonic()-before+330<3000,'Stage3 time cap'
        run(tag,f'dev{tag}',seed,60,'solver316.py',330)
    seal('DEVELOPMENT_OUTPUT_SEAL',[ROOT/f'generated/solver/dev{t}.output.json' for t in tags])
    rows=[]
    for tag in tags:
        result=json.loads((ROOT/f'generated/solver/dev{tag}.output.json').read_text());row=grade(tag,result,f'dev{tag}')
        diag=classify(tag,result);row.update(diagnostic=diag,miss_cause=None if row['success'] else diag['classification'],seconds=result['seconds'])
        rows.append(row)
    k=sum(r['success'] for r in rows);counts={s:sum(r['miss_cause']==s for r in rows) for s in ['NOISE','DISCOVERY','INFORMATION','UNRESOLVED']}
    good=k>=6 and counts['NOISE']+counts['DISCOVERY']+counts['UNRESOLVED']<=1
    save('DEVELOPMENT.json',dict(status='PASS' if good else 'FAIL',successes=k,of=8,miss_counts=counts,rows=rows,stage_seconds=time.monotonic()-before,checkpoint=clock('stage3_checkpoint')))
    print(json.dumps(dict(stage='development',status='PASS' if good else 'FAIL',successes=k,miss_counts=counts)),flush=True)
    return good

def null_packet(plant,tag):
    # Byte-for-byte construction rule from270, using this rung's fixed null tags.
    r=random.Random(tag);ct=[];n=plant['params']['n']
    for row in plant['ciphertext']:
        out=row[:7]
        for _ in row[7:]:
            x=r.randrange(n-1);out.append(x+(x>=out[-1]))
        ct.append(out)
    return dict(tag=tag,params=plant['params'],ciphertext=ct)

def rung():
    clock('stage4_before');assert json.loads((ROOT/'DEVELOPMENT.json').read_text())['status']=='PASS'
    tags=list(range(316300000,316300008));seeds=list(range(316310000,316310008))
    freeze('RUNG',tags,seeds,'>=3/4 plants at98% with physical/equivalence certificates, 0/4 accepted nulls; all null pipelines complete',3000)
    for i in range(4):
        plant(9,316300000+i)
        packet=json.loads((ROOT/f'generated/solver/packet{316300000+i}.input.json').read_text())
        save(f'generated/solver/packet{316300004+i}.input.json',null_packet(packet,316300004+i))
    seal('RUNG_INPUT_SEAL',[ROOT/f'generated/solver/packet{t}.input.json' for t in tags])
    for tag,seed in zip(tags,seeds):run(tag,f'rung{tag}',seed,60,'solver316.py',330)
    seal('RUNG_OUTPUT_SEAL',[ROOT/f'generated/solver/rung{t}.output.json' for t in tags])
    rows=[];nulls=[]
    for tag in tags[:4]:
        result=json.loads((ROOT/f'generated/solver/rung{tag}.output.json').read_text());rows.append(grade(tag,result,f'rung{tag}'))
    for i,tag in enumerate(tags[4:]):
        result=json.loads((ROOT/f'generated/solver/rung{tag}.output.json').read_text())
        packet=json.loads((ROOT/f'generated/solver/packet{tag}.input.json').read_text());plant_packet=json.loads((ROOT/f'generated/solver/packet{tags[i]}.input.json').read_text())
        assert packet==null_packet(plant_packet,tag)
        assert all(x!=y for b in packet['ciphertext'] for x,y in zip(b,b[1:]))
        nulls.append(dict(tag=tag,accepted=result['accepted'],completed=not result.get('return_status','').endswith('TIMEOUT'),seconds=result['seconds'],meaning='No accepted witness within frozen search, not a complete N9 census'))
    k=sum(r['success'] for r in rows);nk=sum(r['accepted'] for r in nulls);good=k>=3 and nk==0 and all(r['completed'] for r in nulls)
    save('RUNG.json',dict(status='PASS' if good else 'FAIL',plants=k,of_plants=4,nulls_accepted=nk,of_nulls=4,rows=rows,nulls=nulls,checkpoint=clock('stage4_checkpoint')))
    print(json.dumps(dict(stage='rung',status='PASS' if good else 'FAIL',plants=k,nulls_accepted=nk)),flush=True)

if __name__=='__main__':
    if development():rung()
    else:save('RUNG.json',dict(status='NOT RUN',blocker='Stage3 binding development gate failed; fresh rung inputs not generated',checkpoint=clock('stage4_not_run')))
