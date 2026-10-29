"""Gated development, frozen rung and descriptive probe. All answers withheld
from solver processes; full output cohorts sealed before evaluator reads them.
"""
import itertools,json,random,time
from fractions import Fraction as Q
from common import ROOT,REPO,save,clock,digest,history,canon
from solver289 import physical,legal
from validate289 import seal,run
from prior270 import score

NATIVE_CAP=120
WHOLE_CAP=210

def null_packet(plant,tag):
    r=random.Random(tag);ct=[];n=plant['params']['n']
    for row in plant['ciphertext']:
        out=row[:7]
        for _ in row[7:]:
            x=r.randrange(n-1);out.append(x+(x>=out[-1]))
        ct.append(out)
    return dict(tag=tag,params=plant['params'],ciphertext=ct)

def plant(n,tag,stem):
    p,ct,answer=history().make_case(n,4,tag);packet=dict(tag=tag,params=p,ciphertext=ct)
    save(f'generated/solver/{stem}.input.json',packet)
    save(f'generated/evaluator/{stem}.answer.json',answer)
    return packet

def grade(stem):
    packet=json.loads((ROOT/f'generated/solver/{stem}.input.json').read_text());p=packet['params'];ct=packet['ciphertext']
    result=json.loads((ROOT/f'generated/solver/{stem}.output.json').read_text())
    answer=json.loads((ROOT/f'generated/evaluator/{stem}.answer.json').read_text())
    assert legal(answer['key']) and physical(answer['key'],answer['plaintext'])==ct
    output=result['selected_text'];accuracy=0.;distance=None;certificate=False;scores=None;residual=[]
    cause='search';certpath=None
    if output is not None:
        key=result['selected_key'];assert legal(key) and physical(key,output)==ct
        true=[x for row in answer['plaintext'] for x in row];ret=[x for row in output for x in row]
        distance,permutation=min((sum(x!=perm[y] for x,y in zip(true,ret)),perm) for perm in itertools.permutations(range(p['a'])))
        accuracy=1-distance/len(true)
        aligned=[[permutation[x] for x in row] for row in output];order=[permutation.index(j) for j in range(p['a'])]
        alignedkey={**key,**{field:[key[field][j] for j in order] for field in ('read','actions','pairs')}}
        assert legal(alignedkey) and physical(alignedkey,aligned)==ct
        residual=[(i,t) for i,(x,y) in enumerate(zip(answer['plaintext'],aligned)) for t,(u,v) in enumerate(zip(x,y)) if u!=v]
        assert len(residual)==distance
        certpath=ROOT/f'generated/certificates/{stem}.json'
        save(str(certpath.relative_to(ROOT)),dict(tag=packet['tag'],ciphertext=ct,planted=dict(key=answer['key'],plaintext=answer['plaintext']),returned=dict(key=alignedkey,plaintext=aligned),residual_positions=residual,global_permutation=permutation,both_exact_physical_reencryptions=True))
        certificate=True;planted=score(answer['key'],answer['plaintext'],p);returned=score(key,output,p)
        scores=dict(planted_log=planted['log_score'],returned_log=returned['log_score'],difference=returned['log_score']-planted['log_score'],returned_at_least_planted=Q(returned['exact'])>=Q(planted['exact']))
        cause=None if accuracy>=.98 else ('information' if scores['returned_at_least_planted'] else 'search')
    stats=result['stats'].copy()
    if not stats:
        native=ROOT/f'generated/solver/{stem}.tsv'
        if native.exists():
            lines=native.read_text().splitlines();raw=sum(int(line.split('\t',1)[0]) for line in lines)
            stats.update(full_decode_hits=raw,classes=len(lines),best_decoded_prefix=sum(p['lengths']) if raw else None,post_cap_catalogue_diagnostic=True)
    return dict(tag=packet['tag'],N=p['n'],L=sum(p['lengths']),accuracy=accuracy,distance=distance,returned_key=output is not None,exact_reencryption=certificate,residual_equivalence_certified=certificate,certificate_sha256=digest(certpath) if certpath else None,success=accuracy>=.98 and certificate,miss_cause=cause,scores=scores,stats=stats,seconds=result['seconds'],null_rule_accepted=result['accepted'])

def development():
    clock('stage3_before');validation=json.loads((ROOT/'VALIDATION.json').read_text())
    assert validation['status']=='PASS','Binding Stage2 stop'
    tags=list(range(289100000,289100008))+[270400000,270400001]
    save('DEVELOPMENT_PROTOCOL.json',dict(tags=tags,case_native_seconds=NATIVE_CAP,whole_case_seconds=WHOLE_CAP,solver_seeds=list(range(289110000,289110010)),gate='first8 fresh plants >=6/8 at98% with re-encryption/equivalence and <=1 search miss; two step270 cases descriptive',source='unchanged142/157/197, N9 scale4 length476',checkpoint=clock('stage3_protocol_fixed')))
    for tag in tags:plant(9,tag,f'n9dev{tag}')
    seal('DEVELOPMENT_INPUT_SEAL',[ROOT/f'generated/solver/n9dev{tag}.input.json' for tag in tags])
    for i,tag in enumerate(tags):run(f'generated/solver/n9dev{tag}.input.json',f'n9dev{tag}',289110000+i,NATIVE_CAP,WHOLE_CAP)
    seal('DEVELOPMENT_OUTPUT_SEAL',[ROOT/f'generated/solver/n9dev{tag}.output.json' for tag in tags])
    rows=[grade(f'n9dev{tag}') for tag in tags];fresh=rows[:8];k=sum(r['success'] for r in fresh);misses=sum(r['miss_cause']=='search' for r in fresh)
    save('DEVELOPMENT.json',dict(status='PASS' if k>=6 and misses<=1 else 'FAIL',successes=k,of=8,search_misses=misses,information_misses=sum(r['miss_cause']=='information' for r in fresh),rows=rows,checkpoint=clock('stage3_checkpoint')))
    print(json.dumps(dict(stage='N9_development',successes=k,search_misses=misses,rows=rows)),flush=True)
    return k>=6 and misses<=1

def rung():
    clock('stage4_before');assert json.loads((ROOT/'DEVELOPMENT.json').read_text())['status']=='PASS'
    files=['search289.cpp','solver289.py','solver270.py','common.py','prior270.py','campaign289.py','validate289.py']
    protocol=dict(model='unchanged142/157/197 actual nonuniform TC prior, source/framing/paramsN, scale4, common reset deck identity gauge',native_cap_seconds=NATIVE_CAP,whole_case_cap_seconds=WHOLE_CAP,plants=list(range(289200000,289200004)),nulls=list(range(289300000,289300004)),solver_seeds=list(range(289210000,289210008)),null_rule='accept iff found a complete legal exact-re-encrypting key with strictly positive exact source likelihood within cap; failure to find one is NOT exhaustive exclusion',null_timeout='A whole-pipeline timeout cannot certify completion of the positive-source check and prevents PASS; no post-cap answer is selected.',null_generator='exact270: Python Random(null_tag); preserve every body first7 cells from matching plant, draw remaining labels uniformly except immediately preceding label; no redraw',pass_rule='>=3/4 plants >=98% globally aligned, exact re-encryption and complete two-witness residual certificates, 0/4 nulls accepted with all null checks completed',owner_gate_credit=0,Eye_run=False,checkpoint=clock('stage4_freeze_before_draw'))
    save('FROZEN_PROTOCOL.json',protocol)
    pins={str((ROOT/x).relative_to(REPO)):digest(ROOT/x) for x in files+['FROZEN_PROTOCOL.json']}
    for name in ['source_probability.py','source_bounds.py','prefix.py','posterior.py','likelihood_signature.py']:
        path=REPO/'results/full_partition_scaling_20261029'/name;pins[str(path.relative_to(REPO))]=digest(path)
    path=REPO/'results/differential_crib_solver_20261029/model.py';pins[str(path.relative_to(REPO))]=digest(path)
    save('SOLVER_FREEZE.json',dict(files=pins,checkpoint=clock('stage4_code_sealed_before_draw')))
    tags=[]
    for i in range(4):
        packet=plant(9,289200000+i,f'rung{289200000+i}');null=null_packet(packet,289300000+i)
        save(f'generated/solver/rung{289300000+i}.input.json',null);tags.extend([289200000+i,289300000+i])
    seal('RUNG_INPUT_SEAL',[ROOT/f'generated/solver/rung{tag}.input.json' for tag in tags])
    for i,tag in enumerate(tags):run(f'generated/solver/rung{tag}.input.json',f'rung{tag}',289210000+i,NATIVE_CAP,WHOLE_CAP)
    seal('RUNG_OUTPUT_SEAL',[ROOT/f'generated/solver/rung{tag}.output.json' for tag in tags])
    rows=[grade(f'rung{tag}') for tag in range(289200000,289200004)];nulls=[]
    for tag in range(289300000,289300004):
        nr=json.loads((ROOT/f'generated/solver/rung{tag}.output.json').read_text())
        nulls.append(dict(tag=tag,accepted=nr['accepted'],seconds=nr['seconds'],stats=nr['stats'],rule_evaluation_completed=not nr.get('return_status','').endswith('TIMEOUT'),certificate='A complete legal positive-source witness was found' if nr['accepted'] else 'No complete legal positive-source witness found within frozen cap; NOT a complete N9 key census'))
    k=sum(r['success'] for r in rows);nk=sum(r['accepted'] for r in nulls)
    save('RUNG.json',dict(status='PASS' if k>=3 and nk==0 and all(r['rule_evaluation_completed'] for r in nulls) else 'FAIL',plants=k,of_plants=4,nulls_accepted=nk,of_nulls=4,rows=rows,nulls=nulls,checkpoint=clock('stage4_checkpoint')))
    print(json.dumps(dict(stage='N9_rung',plants=k,nulls=nk)),flush=True)

def probe():
    checkpoint=clock('stage5_before')
    if checkpoint['remaining_seconds']<1800:
        save('PROBE.json',dict(status='NOT RUN',blocker='less than30minutes remain under total cap',checkpoint=checkpoint));return
    pins=json.loads((ROOT/'SOLVER_FREEZE.json').read_text())['files'];assert all(digest(REPO/p)==h for p,h in pins.items())
    tags=list(range(289400000,289400002))
    save('PROBE_PROTOCOL.json',dict(tags=tags,solver_seeds=[289410000,289410001],native_cap_seconds=NATIVE_CAP,whole_case_cap_seconds=WHOLE_CAP,frozen_v2=True,checkpoint=checkpoint))
    for tag in tags:plant(11,tag,f'probe{tag}')
    seal('PROBE_INPUT_SEAL',[ROOT/f'generated/solver/probe{tag}.input.json' for tag in tags])
    for i,tag in enumerate(tags):run(f'generated/solver/probe{tag}.input.json',f'probe{tag}',289410000+i,NATIVE_CAP,WHOLE_CAP)
    seal('PROBE_OUTPUT_SEAL',[ROOT/f'generated/solver/probe{tag}.output.json' for tag in tags])
    rows=[grade(f'probe{tag}') for tag in tags]
    save('PROBE.json',dict(status='DESCRIPTIVE ONLY',rows=rows,checkpoint=clock('stage5_checkpoint')))

def main():
    if development():rung();probe()
    else:
        save('RUNG.json',dict(status='NOT RUN',blocker='Stage3 binding development gate failed'))
        save('PROBE.json',dict(status='NOT RUN',blocker='Stage3 binding development gate failed'))
if __name__=='__main__':main()
