"""Clean summary regeneration from sealed outputs; no scientific search.

Replays use the independent card-position scatter in solver270.physical.
Accuracy is recomputed from a confusion table rather than the grader's direct
permutation Hamming comparisons. All retained certificates are replayed.
"""
import itertools,json,math
from fractions import Fraction as Q
from common import ROOT,REPO,save,clock,digest,history
from solver270 import physical,legal,parse_witness
from campaign289 import null_packet

def read(name):return json.loads((ROOT/name).read_text())

def verify_seal(name):
    row=read(name+'.json')
    assert all(digest(ROOT/p)==h for p,h in row['files'].items()),name
    return dict(name=name,files=len(row['files']),all_hashes_match=True)

def audit_plant(stem):
    packet=read(f'generated/solver/{stem}.input.json');tag=packet['tag'];p=packet['params'];ct=packet['ciphertext']
    rp,rct,answer=history().make_case(p['n'],4,tag)
    assert json.loads(json.dumps(rp))==p and rct==ct
    stored=read(f'generated/evaluator/{stem}.answer.json');assert stored==json.loads(json.dumps(answer))
    assert legal(answer['key']) and physical(answer['key'],answer['plaintext'])==ct
    output=ROOT/f'generated/solver/{stem}.output.json';row=dict(tag=tag,input_seed_replayed=True,planted_physical_reencryption=True)
    if not output.exists():return row
    result=json.loads(output.read_text());row['output_sha256']=digest(output)
    if result['selected_text'] is not None:
        key=result['selected_key'];pt=result['selected_text'];assert legal(key) and physical(key,pt)==ct
        a=p['a'];confusion=[[0]*a for _ in range(a)]
        for truth,ret in zip(answer['plaintext'],pt):
            for x,y in zip(truth,ret):confusion[x][y]+=1
        matches=max(sum(confusion[perm[j]][j] for j in range(a)) for perm in itertools.permutations(range(a)))
        row.update(returned_physical_reencryption=True,accuracy=matches/sum(p['lengths']),distance=sum(p['lengths'])-matches)
        certificate=ROOT/f'generated/certificates/{stem}.json'
        if certificate.exists():
            cert=json.loads(certificate.read_text());assert cert['ciphertext']==ct
            for name in ('planted','returned'):
                witness=cert[name];assert legal(witness['key']) and physical(witness['key'],witness['plaintext'])==ct
            differences=[[i,t] for i,(x,y) in enumerate(zip(cert['planted']['plaintext'],cert['returned']['plaintext'])) for t,(u,v) in enumerate(zip(x,y)) if u!=v]
            assert differences==cert['residual_positions'] and len(differences)==row['distance']
            row.update(two_complete_witness_certificate=True,certificate_sha256=digest(certificate))
    return row

def audit_classes(stem):
    packet=read(f'generated/solver/{stem}.input.json');p=packet['params'];ct=packet['ciphertext'];native=ROOT/f'generated/solver/{stem}.tsv'
    if not native.exists():return dict(stem=stem,classes=0,native_output=False)
    result=read(f'generated/solver/{stem}.output.json')
    if result.get('return_status') in ('WHOLE_CASE_TIMEOUT','NATIVE_CASE_TIMEOUT'):
        # A capped raw catalogue cannot become a post-cap selected output.
        assert not result['accepted'] and result['selected_text'] is None
        return dict(stem=stem,capped=True,selected_after_cap=False)
    count=0
    for line in native.read_text().splitlines():
        _,_,_,_,encoded,*fields=line.split('\t');key=parse_witness(fields,p)
        assert legal(key)
        text=history().old.decode(key,ct);assert text is not None and physical(key,text)==ct
        names={};canonical=''.join(str(names.setdefault(x,len(names))) for row in text for x in row)
        assert canonical==encoded;count+=1
    assert count==result['all_class_representatives_independently_replayed']
    assert digest(native)==result['candidate_sha256']
    return dict(stem=stem,classes=count,all_representatives_replayed=True)

def regenerate():
    seals=[];plants=[];class_replays=[];comparisons=[];nulls=[];rational_tvs=[]
    for name in ['VALIDATION_OUTPUT_SEAL','DEVELOPMENT_INPUT_SEAL','DEVELOPMENT_OUTPUT_SEAL','RUNG_INPUT_SEAL','RUNG_OUTPUT_SEAL','PROBE_INPUT_SEAL','PROBE_OUTPUT_SEAL']:
        if (ROOT/(name+'.json')).exists():seals.append(verify_seal(name))
    for n,tag in [(7,197450000),(7,197450001),(9,270400000),(9,270400001),(11,270500000),(11,270500001)]:plants.append(audit_plant(f'profile{tag}'))
    for tag in range(197450000,197450008):
        plants.append(audit_plant(f'dev{tag}'));class_replays.append(audit_classes(f'dev{tag}'))
        result=read(f'generated/solver/dev{tag}.output.json')
        oracle=json.loads((REPO/f'results/full_partition_scaling_20261029/generated/posterior/case{tag}.json').read_text())
        found={tuple(r['plaintext']):Q(r['weight']) for r in result['classes'] if Q(r['weight'])>0};z=sum(found.values())
        found={t:w/z for t,w in found.items()};exact={tuple(r['plaintext']):Q(r['posterior']) for r in oracle['normalized_weights']}
        tv=sum(abs(found.get(t,Q(0))-exact.get(t,Q(0))) for t in found.keys()|exact.keys())/2
        assert tv<=Q(1,50);rational_tvs.append(dict(tag=tag,TV_exact=str(tv)))
    for receipt,prefix in [('DEVELOPMENT.json','n9dev'),('RUNG.json','rung'),('PROBE.json','probe')]:
        if not (ROOT/receipt).exists():continue
        data=read(receipt)
        for stored in data.get('rows',[]):
            stem=f'{prefix}{stored["tag"]}';row=audit_plant(stem);plants.append(row);class_replays.append(audit_classes(stem))
            assert row.get('distance')==stored['distance']
            if stored['returned_key']:
                assert abs(row['accuracy']-stored['accuracy'])<1e-15 and row['certificate_sha256']==stored['certificate_sha256']
            comparisons.append(dict(tag=stored['tag'],independent_grade_match=True))
        for nr in data.get('nulls',[]):
            tag=nr['tag'];stem=f'rung{tag}';packet=read(f'generated/solver/{stem}.input.json')
            matching=read(f'generated/solver/rung{tag-100000}.input.json')
            assert null_packet(matching,tag)==packet
            assert [r[:7] for r in matching['ciphertext']]==[r[:7] for r in packet['ciphertext']]
            assert all(x!=y for r in packet['ciphertext'] for x,y in zip(r,r[1:]))
            result=read(f'generated/solver/{stem}.output.json')
            if result['selected_text'] is not None:assert legal(result['selected_key']) and physical(result['selected_key'],result['selected_text'])==packet['ciphertext']
            if not result['accepted']:assert all(Q(c['source'])==0 for c in result['classes'])
            class_replays.append(audit_classes(stem));nulls.append(dict(tag=tag,seed_opening_no_double_replay=True,accepted=result['accepted'],exhaustive_N9_exclusion=False))
    pins=read('SOLVER_FREEZE.json')['files'] if (ROOT/'SOLVER_FREEZE.json').exists() else {str((ROOT/x).relative_to(REPO)):h for x,h in read('VALIDATION_PROTOCOL.json')['pins'].items()}
    assert all(digest(REPO/p)==h for p,h in pins.items())
    return dict(profile=read('PROFILE.json'),controls=read('CONTROLS.json'),validation=read('VALIDATION.json'),
        development=read('DEVELOPMENT.json') if (ROOT/'DEVELOPMENT.json').exists() else dict(status='NOT RUN',blocker='Stage2 binding validation failed'),
        rung=read('RUNG.json') if (ROOT/'RUNG.json').exists() else dict(status='NOT RUN',blocker='Stage2 binding validation failed'),
        probe=read('PROBE.json') if (ROOT/'PROBE.json').exists() else dict(status='NOT RUN',blocker='Stage2 binding validation failed'),
        replay=dict(plants=plants,classes=class_replays,nulls=nulls,grades=comparisons,seals=seals,rational_N7_TV=rational_tvs,all_frozen_code_pins_match=True),owner_gate_credit=0,Eye_run=False,readable_text=False)

def main():
    clock('audit_before');summary=regenerate();save('SUMMARY.json',summary)
    # A clean second regeneration does not use the saved summary as an input.
    again=regenerate();assert summary==again
    save('AUDIT.json',dict(status='PASS',clean_summary_regeneration_twice_identical=True,plant_replays=len(summary['replay']['plants']),class_representatives_replayed=sum(r.get('classes',0) for r in summary['replay']['classes']),null_replays=len(summary['replay']['nulls']),rational_N7_TV=summary['replay']['rational_N7_TV'],all_code_pins_and_seals_match=True,checkpoint=clock('audit_checkpoint')))
    print(json.dumps(read('AUDIT.json')),flush=True)
if __name__=='__main__':main()
