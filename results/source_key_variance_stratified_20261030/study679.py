"""Excluded pilot, runtime gate, complete legal rectangles and validation."""
from run679 import *
import copy
import statistics
import instruments679 as I
import matrix679 as M
import auditor679 as A

def score_stage(folder,slow=False):
    t=time.monotonic();sources=load(folder/'sources.json');keys=load(folder/'keys.json')
    packets=list(rows(folder/'packets.jsonl'))
    plan=load(folder/'PLAN.json')
    dims={l:(len(v['sources']),len(v['keys'])) for l,v in plan['specs'].items()}
    I.assert_reuse(sources,keys,packets,dims)
    times=dict(primary=0.,independent=0.,physical=0.,slow_discovery=0.,reuse=time.monotonic()-t)
    result=[];chars=0;audits=[]
    with (folder/'rows.jsonl').open('x') as f:
        for index,p in enumerate(packets):
            t=time.monotonic();r=I.measure(p);times['primary']+=time.monotonic()-t
            t=time.monotonic();other=I.recount(p['S'],p['H']);times['independent']+=time.monotonic()-t
            for k in other:assert r[k]==other[k],(p['language'],p['row'],p['column'],p['arm'],k)
            t=time.monotonic()
            for a,b in zip(p['pt'],p['S']):
                assert I.physical(p['key'],a)==b
                assert I.physical(p['key'],b,True)==a
                chars+=len(a)
            times['physical']+=time.monotonic()-t
            if slow:
                t=time.monotonic();h=I.rediscover(p['S']);times['slow_discovery']+=time.monotonic()-t
                assert h==p['H']
                audits.append(dict(language=p['language'],row=p['row'],column=p['column'],arm=p['arm'],passages=len(h)))
            result.append(r);f.write(json.dumps(r,sort_keys=True,allow_nan=False)+'\n')
            if (index+1)%64==0:clock(folder.name+'_scored_'+str(index+1))
    save(folder/'timing.json',dict(seconds=times,packets=len(packets),sources=len(sources),cores=len(keys),
        characters_each_direction=chars,slow_audits=audits))
    return result,times

def attempts(folder):
    s=load(folder/'sources.json');k=load(folder/'keys.json')
    return dict(sources=[dict(q=x['q'],hash=x['source_hash'],complete_hash=x['complete_source_hash'],
             book=x['source']['book'],structural_attempts=x['source']['structural_attempts'],
             rejections=x['source']['rejections'],rejected_plans_hash=js_hash(x['source']['rejected_plans']),
             baseline_events_hash=js_hash(x['source']['baseline_events'])) for x in s],
        keys=[dict(q=x['q'],core_hash=x['core_hash'],common_deck_hash=x['common_deck_hash'],
             scientific_arm_hashes=x['hashes'],complete_arm_hashes=x['complete_key_hashes'],
             base_attempts=x['base']['attempts'],core_attempts=x['core']['core_attempts']) for x in k],
        failures=load(folder/'failures.json'))

def pilot():
    clock('stage3_excluded_pilot_before');assert load(D/'CONTROLS.json')['status']=='PASS'
    t0=time.monotonic();folder,generation=generate('pilot');rs,times=score_stage(folder,True)
    clock('stage3_pilot_counter_physical_slow_checkpoint')
    replay,replay_seconds=generate('pilot','pilot_replay')
    for name in ('sources.json','keys.json','cells.json','packets.jsonl','failures.json'):
        assert (folder/name).read_bytes()==(replay/name).read_bytes(),name
    t=time.monotonic();z,b=M.report(rs,folder/'small_report',n=2,m=4)
    small_report_seconds=time.monotonic()-t
    # Rehearse the complete planned report/uncertainty paths, with a disclosed
    # deterministic tiling only for cost measurement, never scientific estimates.
    tiled=[]
    by={(r['language'],r['row'],r['column'],r['arm']):r for r in rs}
    for l in ('en','fi'):
        for i in range(4):
            for j in range(32):
                for a in ARMS:
                    r=copy.deepcopy(by[l,i%2,j%4,a]);r.update(row=i,column=j);tiled.append(r)
    t=time.monotonic();zz,bb=M.report(tiled,folder/'full_report_rehearsal')
    full_report_seconds=time.monotonic()-t
    t=time.monotonic();M.close(zz,A.summary(tiled));second=A.bootstrap(tiled,M.indices())
    errors=M.close(bb,second);M.close(M.boot_summary(bb),M.boot_summary(second))
    independent_report_seconds=time.monotonic()-t
    assert M.markdown(load(folder/'full_report_rehearsal/SUMMARY.json'))==(folder/'full_report_rehearsal/TABLES.md').read_text()
    per_packet=sum(times[x] for x in ('primary','independent','physical'))/len(rs)
    slow_per=times['slow_discovery']/len(rs)
    # Generation includes4sources+8cores; scale conservatively by the larger
    # full64/8core ratio rather than concealing fixed startup costs.
    fixed=generation+replay_seconds+full_report_seconds+independent_report_seconds
    main_generation_forecast=generation*8
    replay_generation_forecast=replay_seconds*8
    forecast=main_generation_forecast+512*per_packet+64*slow_per+replay_generation_forecast+16*per_packet+full_report_seconds+independent_report_seconds+120
    remaining=clock('stage3_pilot_runtime_gate_before')+RESERVE
    fits=2*forecast+RESERVE<=remaining
    receipt=dict(status='PASS' if fits else 'RUNTIME_STOP',excluded=True,
        dimensions_per_language=[2,4],sources=4,cores=8,arm_keys=16,paired_cells=16,packets=32,
        generation_seconds=generation,reuse_and_counter_physical_slow_seconds=times,
        seed_replay_seconds=replay_seconds,seed_replayed_sources=4,seed_replayed_cores=8,seed_replayed_packets=32,
        small_reporting_uncertainty_seconds=small_report_seconds,full_4x32_reporting_uncertainty_seconds=full_report_seconds,
        independent_full_reporting_uncertainty_seconds=independent_report_seconds,
        full_reporting_tiling='Excluded deterministic repetition of2x4pilot values for software/runtime only; not fresh sources/keys/cells',
        fixed_measured_cost_seconds=fixed,per_packet_counter_physical_seconds=per_packet,
        per_packet_slow_discovery_seconds=slow_per,main_generation_forecast_seconds=main_generation_forecast,
        replay_generation_forecast_seconds=replay_generation_forecast,remaining_forecast_seconds=forecast,
        doubled_forecast_plus_delivery_reserve_seconds=2*forecast+RESERVE,remaining_cap_seconds=remaining,
        target_full_study_seconds=5400,remaining_forecast_below90min=forecast<=5400,
        observed_small_effects_do_not_stop=True,bootstrap_comparison_max_error=max(errors,default=0),
        seconds=time.monotonic()-t0,attempts=attempts(folder))
    save(D/'PILOT.json',receipt);clock('stage3_excluded_pilot_checkpoint')
    if not fits:
        save(D/'SUMMARY.json',dict(status='RUNTIME_STOP',reason='Doubled remaining forecast plus1500s reserve exceeds cap'))
        (D/'TABLES.md').write_text(M.markdown(load(D/'SUMMARY.json')))

def main():
    clock('stage4_both_main_rectangles_before');assert load(D/'PILOT.json')['status']=='PASS'
    folder,seconds=generate('main');rs,times=score_stage(folder)
    assert len(rs)==512
    clock('stage4_all_originals_recounted_physical_checkpoint')
    t=time.monotonic();z,b=M.report(rs,D);report_seconds=time.monotonic()-t
    save(folder/'bootstrap_all.json',b)
    save(D/'SOURCE_KEY_MANIFEST.json',attempts(folder))
    save(D/'CELL_MANIFEST.json',load(folder/'cells.json'))
    save(D/'MAIN.json',dict(status='COMPLETE_PENDING_VALIDATION',sources=8,cores=64,arm_keys=128,
        paired_cells=256,original_packets=512,bodies=4608,characters_each_direction=512*1027,
        generation_seconds=seconds,timing=times,report_uncertainty_seconds=report_seconds,
        J5={l:{a:sum(r['J5'] for r in rs if r['language']==l and r['arm']==a) for a in ARMS} for l in ('en','fi')},
        C5={l:{a:sum(r['C5'] for r in rs if r['language']==l and r['arm']==a) for a in ARMS} for l in ('en','fi')},
        zero_outcome_replacements=True,packets=pin(folder/'packets.jsonl'),rows=pin(folder/'rows.jsonl')))
    save(D/'NUMERICAL_SEAL.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),
        files=[pin(D/n) for n in ('SUMMARY.json','TABLES.md','BOOTSTRAP.json','BOOTSTRAP_INDICES.json','SOURCE_KEY_MANIFEST.json','CELL_MANIFEST.json','MAIN.json')]))
    clock('stage4_both_rectangles_numerical_seal_checkpoint')

def validate():
    clock('stage5_validation_before');checkfreeze();t0=time.monotonic()
    main=F/'main';rs=list(rows(main/'rows.jsonl'));by={(r['language'],r['row'],r['column'],r['arm']):r for r in rs}
    plan=load(D/'PROTOCOL.json');wanted={l:{(q['row'],q['column']) for q in plan['slow_cells'][l]} for l in ('en','fi')}
    assert all(len(v)==16 and len({j for i,j in v})==16 and len({i for i,j in v})==4 for v in wanted.values())
    audits=[];packets={};slow_seconds=0
    for p in rows(main/'packets.jsonl'):
        key=(p['language'],p['row'],p['column'],p['arm']);packets[key]=p
        if (p['row'],p['column']) not in wanted[p['language']]:continue
        t=time.monotonic();h=I.rediscover(p['S']);assert h==p['H']
        r=I.recount(p['S'],h)
        for f in r:assert r[f]==by[key][f],(key,f,r[f],by[key][f])
        slow_seconds+=time.monotonic()-t
        audits.append(dict(language=key[0],row=key[1],column=key[2],arm=key[3],passages=len(h),status='PASS'))
        if len(audits)%8==0:clock('stage5_slow_rediscovered_'+str(len(audits)))
    assert len(audits)==64
    clock('stage5_32_distinct_cells_64_packets_slow_checkpoint')
    # New process, empty output storage; actual sources, bases, cores and both
    # arm keys are regenerated. The8selected paired cells cover all8source rows.
    replay,gen_seconds=generate('main','main_seed_replay',plan['replay_cells'])
    for name in ('sources.json','keys.json','failures.json'):
        assert (main/name).read_bytes()==(replay/name).read_bytes(),name
    replayed=list(rows(replay/'packets.jsonl'));assert len(replayed)==16
    for p in replayed:
        key=(p['language'],p['row'],p['column'],p['arm'])
        assert p==packets[key]
        r=I.measure(p);other=I.recount(p['S'],p['H'])
        assert r==by[key]
        for f in other:assert r[f]==other[f]
        for a,b in zip(p['pt'],p['S']):
            assert I.physical(p['key'],a)==b and I.physical(p['key'],b,True)==a
    # All state-affecting source/key fields, attempt/rejection plans and object
    # metadata were compared, not merely selected scientific hashes.
    clock('stage5_all8sources_64cores_128keys_seed_replay_checkpoint')
    t=time.monotonic();second=A.summary(rs);expected=load(D/'SUMMARY.json')
    errors=M.close(expected,second)
    b=A.bootstrap(rs,load(D/'BOOTSTRAP_INDICES.json'))
    be=M.close(load(main/'bootstrap_all.json'),b)
    M.close(load(D/'BOOTSTRAP.json'),M.boot_summary(b))
    independent_matrix_seconds=time.monotonic()-t
    empty=G/'canonical_empty_rebuild';empty.mkdir(exist_ok=False)
    t=time.monotonic();M.report(rs,empty)
    checks=[]
    for name in ('SUMMARY.json','TABLES.md','BOOTSTRAP.json','BOOTSTRAP_INDICES.json'):
        assert (D/name).read_bytes()==(empty/name).read_bytes(),name
        checks.append(dict(original=pin(D/name),rebuilt=pin(empty/name),byte_identical=True))
    # Independent exact matrix arithmetic produces identical exact rational
    # point components; float sensitivities/bootstrap are compared to2e-9/2e-10.
    save(D/'VALIDATION.json',dict(status='PASS',main_sources=8,main_cores=64,main_arm_keys=128,
        original_physical_encode_decode_packets=512,original_characters_each_direction=512*1027,
        original_two_counter_routes_packets=512,raw_lag_and_opportunity_arrays_compared=1024,
        slow_distinct_source_key_cells_per_language=16,slow_distinct_source_key_cells_total=32,
        slow_packets_both_arms=64,slow_unique_source_draws=8,slow_audits=audits,slow_seconds=slow_seconds,
        initially_empty_seed_replay=True,regenerated_sources=8,regenerated_cores=64,regenerated_arm_keys=128,
        complete_objects_attempt_rejection_histories_byte_identical=[dict(original=pin(main/n),replay=pin(replay/n)) for n in ('sources.json','keys.json','failures.json')],
        replayed_complete_paired_cells=8,replayed_complete_packets=16,seed_replay_generation_seconds=gen_seconds,
        replay_comparisons=['complete source objects','complete base/core/arm key objects','attempt/rejection histories',
          'all scientific hashes','canonical maps','ciphertexts','plaintexts','measured rows','physical encode/decode'],
        independent_matrix_all_components_summaries_missing_rectangles_sensitivity=True,
        independent_bootstrap_indices_replayed_draws_per_language=2000,
        maximum_matrix_float_difference=max(errors,default=0),maximum_bootstrap_float_difference=max(be,default=0),
        independent_matrix_seconds=independent_matrix_seconds,canonical_json_markdown_byte_comparisons=checks,
        canonical_rebuild_seconds=time.monotonic()-t,unresolved_scientific_discrepancies=0,
        total_seconds=time.monotonic()-t0))
    save(D/'COMPLETION.json',dict(status='COMPLETE',scientific_validation='PASS',unknown_readable_text=False,
        Eye_input_read_hash_fit=False,recovery_gate_credit=0,new_family_preference=False))
    clock('stage5_validated_complete_checkpoint')

if __name__=='__main__':
    {'pilot':pilot,'main':main,'validate':validate}[sys.argv[1]]()
