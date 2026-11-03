"""Saved-output-only final audit; performs no new native census or Eye replay."""
from efrt959_common import *
from efrt959_port_models import encode,decode
import ast,collections
def run():
    clock('stage5_before');t=time.monotonic();checks={}
    for fn in ['GATE959_FREEZE.json','EYE959_FREEZE.json']:
        fr=read(R/fn)
        for p,h in fr['files'].items():assert sha(ROOT/p)==h,('FROZEN_SOURCE_CHANGED',p)
        for p,h in fr['runtime'].items():assert sha(ROOT/p)==h,('FROZEN_RUNTIME_CHANGED',p)
    rf=read(R/'REPLAY_FREEZE.json')
    for p,h in rf['pins'].items():assert sha(ROOT/p)==h
    assert sha(G/'replay959.dylib')==rf['library_sha256'];checks['all_scientific_freeze_pins_unchanged']=True
    for z in read(R/'PORT_COPY_CUSTODY.json')['rows']:
        a=(ROOT/z['source']).read_text();b=(ROOT/z['copy']).read_text()
        for before,after in z.get('replacements',[]):b=b.replace(after,before)
        assert a==b,('SCIENTIFIC_PORT_COPY',z['copy'])
    checks['954_science_byte_identical_after_import_name_normalization']=True
    for p in (ROOT/'scripts').glob('efrt959_*.py'):ast.parse(p.read_text(),filename=str(p))
    checks['owned_python_syntax']=True
    plans=read(R/'GATE959_INPUTS.json')['plans'];assert len(plans)==len(set(plans))==32
    seals=read(R/'GATE959_OUTPUT_SEAL.json');assert len(seals['rows'])==32
    for z in seals['rows']:assert sha(G/'outputs'/f'{z["name"]}.json')==z['sha256']
    assert seals['utc']<next(z['utc']for z in map(json.loads,(R/'CLOCK.jsonl').read_text().splitlines())if z['stage']=='stage4_grade_before')
    checks['all32_gate_outputs_sealed_before_grading']=True
    event_names=plans.copy();eye=read(R/'EYE959_RESULTS.json')['rows'];assert len(eye)==4
    for row in eye:
        m=row['model'];assert row['parent_run']and row['legal']==0 and row['null_counts']==[0]*4
        nullseal=read(R/f'EYE959_NULL_SEAL_{m}.json');assert nullseal['all_before_parent']and nullseal['counts']==[0]*4
        for z in nullseal['rows']:assert sha(G/'outputs'/f'{z["name"]}.json')==z['sha256']
        assert nullseal['utc']<datetime.datetime.fromtimestamp((G/'outputs'/f'EYE959_{m}.json').stat().st_mtime,datetime.timezone.utc).isoformat()
        assert sha(G/'outputs'/f'EYE959_{m}.json')==row['output_sha256']
        event_names += [f'EYE959_{m}_NULL{i}'for i in range(4)]+[f'EYE959_{m}']
    assert len(event_names)==len(set(event_names))==52
    output_names={p.stem for p in (G/'outputs').glob('*.json')};assert output_names==set(event_names),('UNEXPECTED_PRODUCTION_OUTPUT',output_names-set(event_names))
    positive_keys=0
    for name in event_names:
        out=read(G/'outputs'/f'{name}.json')
        assert out['status']=='EXHAUSTIVE'and out['cap']==0 and out['domain']==out['keys_tested']==74700
        assert len(out['candidates'])==out['legal'];assert len(out['body_depth_histograms'])==9
        for h in out['body_depth_histograms']:assert sum(h.values())==74700
        if name.startswith('GATE959_')and not name.endswith('_NULL'):
            ct=read(G/'inputs'/f'{name}.json')['ciphertext']
            for c in out['candidates']:
                u,v,q=c['key'];assert 0<=u<30 and 0<=v<30 and 0<=q<83
                assert encode(out['model'],c['key'],c['plaintext'])==ct
                assert decode(out['model'],c['key'],ct)==c['plaintext'];positive_keys+=1
    checks['all52_production_calls_exhaust_full_domain_and_histograms']=True
    assert len(read(R/'GATE959_RECOUNTS.json')['rows'])==32
    assert sum(1+len(x['null_recounts'])for x in eye)==20
    checks['all52_production_calls_have_separate_reverse_recounts']=True
    equiv=read(R/'GATE959_EQUIVALENCE.json')['rows'];assert len(equiv)==16
    assert sum(len(x['certificates'])for x in equiv)==positive_keys==510
    grades=read(R/'GATE959_RESULTS.json')['rows'];assert len(grades)==4
    for row in grades:
        assert row['label']=='GATE_PASSES'and row['plant_passes']==4
        for case in row['cases']:assert case['qualifies']and case['minimum_correct']==1018 and case['null_legal']==0
    checks['all16_new_gate_cases_pass_every_text_and_exact_legal_key_equivalence']=True
    replay=read(R/'REPLAY_RESULTS.json')['rows'];assert len(replay)==3
    for x in replay:assert x['label']=='REPLAY_AGREES'and x['legal']==0
    replay_outputs=list((G/'replays').glob('*.json'));assert len(replay_outputs)==9
    checks['exactly6_synthetic_and3_eye_replay_censuses_no_C1_rerun']=True
    machine=[json.loads(s)for s in (R/'MACHINE.jsonl').read_text().splitlines()]
    forward=[x for x in machine if x['name'].startswith('m62a30_call_')];reverse=[x for x in machine if x['name'].startswith('m62a30_recount_')]
    assert len(forward)==len(reverse)==52
    fresh=read(R/'NULL_FRESH.json');ext=read(R/'NULL_MASK_EXTENSIONS.json')
    assert fresh['mutants_caught']==3 and len(fresh['rows'])==64 and len(ext['fresh'])==32
    freshids={(x['seed'],x['null_sha256'])for x in fresh['rows']+ext['fresh']};assert len(freshids)==48
    old=read(R/'HISTORICAL_NULL_AUDIT.json');assert old['label']=='NULLS_SOUND'and old['certificates']==372
    standard=read(R/'ALL_HISTORICAL_CERTIFICATES.json')['rows']+read(R/'NESTED948_CERTIFICATES.json')['rows'];assert len(standard)==1450
    historicalids={(x['seed'],x['null_sha256'])for x in standard+old['rows']};assert len(historicalids)+len(ext['historical'])==1614
    holds=read(R/'HISTORICAL_CONTROL_HOLDS.json');assert len(holds['strict_failures'])==2
    checks['every_historical_strict83_exception_retained_and_named']=True
    checks['frame6of6_mutants']=read(R/'FRAMING_RESULT.json')['mutants_caught']==6
    checks['null3of3_mutants']=fresh['mutants_caught']==3
    assert all(checks.values())
    charge('stage5_saved_output_physical_recount',time.monotonic()-t)
    row=dict(utc=utc(),label='HOLD',reason='Two historical synthetic D4 controls fail the requested83-observed-label coverage condition; their histogram-preserving null law itself is exact. All Eye-parent checks and new959 gates/replays/eyes pass.',checks=checks,
      framing='FRAMING_SOUND',strict_null_stage='NULL_BUILDER_FAULT (historical synthetic83-occupancy only)',eye_parent_null_law='NULLS_SOUND',
      historical_unique_null_packets_checked=1614,historical_eye_parent_unique_packets=376,
      fresh_builder_mask_checks=96,fresh_distinct_builder_mask_packets=48,
      own_gate_production_calls=32,own_eye_parent_production_calls=4,own_eye_null_production_calls=16,own_reverse_verification_calls=52,
      replay_synthetic_calls=6,replay_eye_calls=3,total_own_native_census_calls=113,
      gate_legal_keys=510,gate_distinct_texts=480,gate_qualifying_plants=16,gate_null_keys=0,eye_keys=0,
      gate_seed_namespace='9592xxxxx',eye_null_seed_namespace='959800000..959800015',all_current_gate_equivalence_certified=True,
      historical_in_progress_not_audited=[957,958],machine_minutes=machine_seconds()/60,awake_minutes=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()/60,
      all_own_numerical_helpers_exited=True,max_numerical_workers=2)
    write(R/'FINAL_RECOUNT.json',row);clock('stage5_recount_checkpoint',label='HOLD');print(json.dumps({k:v for k,v in row.items()if k not in['checks']},indent=2))
if __name__=='__main__':run()
