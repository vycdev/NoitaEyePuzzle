from experiment426 import *

def main():
    begin=clock('closeout before exact replays');checkpins();checkpins('SAMPLER_SEAL.json');checkpins('EXECUTION_SEAL.json');checkpins('TOY_LAW_SEAL.json')
    GEN.joinpath('tmp').mkdir(exist_ok=True);GEN.joinpath('cache').mkdir(exist_ok=True)
    e=env();e.update(TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'),CLANG_MODULE_CACHE_PATH=str(GEN/'cache'/'clang'))
    priority=dict(requested_nice_increment=10)
    try:priority['nice_after']=os.nice(10)
    except OSError as ex:priority.update(request_denied=str(ex),inherited_nice=os.getpriority(os.PRIO_PROCESS,0))
    priority.update(computational_workers=1,numerical_threads=1,initial_compiler_temp_note='The initial compiler invocation did not explicitly override inherited TMPDIR. The final rebuild is explicitly task-local; no outside retained temporary files or unrelated processes were inspected.')
    save('PRIORITY.json',priority)
    clock('closeout before task-local compiler and toy replay')
    subprocess.run(['clang++','-O2','-std=c++17',str(OUT/'toy426.cpp'),'-o',str(GEN/'toy426_rebuilt')],check=True,cwd=ROOT,env=e,timeout=60)
    dst=GEN/'toy_replay.json'
    with dst.open('w') as f:subprocess.run([str(GEN/'toy426_rebuilt'),'100000'],check=True,stdout=f,env=e,timeout=600)
    assert dst.read_bytes()==(OUT/'TOY.json').read_bytes()
    # All proposed fullsize physical action choices, not merely the sampled bit bank.
    fixtures=json.loads((GEN/'geometry_fixtures.json').read_text())
    choice_checks=0
    for q in fixtures:
        if q['n']!=83:continue
        f,a,ah,bh=q['f'],q['a'],q['ah'],q['bh'];g=q['g'];ig=[0]*83
        for j,x in enumerate(g):ig[x]=j
        if a>=3:
            options=[list(range(83)),g] if f in ['GS','DB'] else [g,ig]
            assert options[0]!=options[1]
        else:options=[list(range(83)) if a==0 else g if a==1 else ig]
        for A in [27,30]:
            if a>=A:continue
            for p in options:
                seen=set();cycles=0
                for j in range(83):
                    if j not in seen:
                        cycles+=1;k=j
                        while k not in seen:seen.add(k);k=p[k]
                distance=83-cycles;assert distance<=8 and distance%2==0
                assert all(q['Q'][p[2*b]]!=2*a for b in range(A));choice_checks+=1
    save('KEY_COUNT_CONTROL.json',dict(status='PASS',fullsize_legal_entry_choices=choice_checks,affine_deck_count=6806,affine_injection_proof='D(0)=beta and D(1)-D(0)=alpha uniquely determine each of82*83 affine permutations modulo prime83.',bank_injection='The two allowed actions differ for every non-anchor named letter. Fixed Q makes T→U injective. All independently selectable choices satisfy raw no-double legality and even transposition distance≤8.'))
    clock('closeout before sealed pilot replay')
    src=GEN/'pilot_jobs.json';dst=GEN/'closeout_pilot_packets.jsonl';assert not dst.exists()
    node('worker426.cjs',[src,dst,time.time()+900],GEN/'closeout_pilot.log',900)
    assert dst.read_bytes()==(GEN/'pilot_packets.jsonl').read_bytes()
    qq=rows(dst);ss=[score(q) for q in qq];sp=GEN/'closeout_pilot_scores.jsonl';stream(sp,ss);assert sp.read_bytes()==(GEN/'pilot_scores.jsonl').read_bytes()
    val=validate(qq,ss,[a for a in read('DESIGN.json')['levels'] if a!='K0'],read('DESIGN.json')['pilot_trials'])
    zz=finalizer(rows(sp),[a for a in read('DESIGN.json')['levels'] if a!='K0']);assert zz==read('PILOT.json')
    node('detector419.cjs',[dst,GEN/'closeout_detector.json'],GEN/'closeout_detector.log',300)
    # Rebuild both the indices from their seed and every exported bootstrap statistic.
    import numpy as np
    trials=sorted({s['trial'] for s in ss});by={(s['id'],s['trial']):s for s in ss};en=[j for j,t in enumerate(trials) if by['K0',t]['language']=='en'];fi=[j for j,t in enumerate(trials) if by['K0',t]['language']=='fi']
    r=np.random.default_rng(426300000);ix=np.concatenate([r.choice(en,(2000,len(en))),r.choice(fi,(2000,len(fi)))],axis=1)
    assert ix.tolist()==rows(GEN/'pilot_bootstrap_indices.jsonl');bb=read('PILOT_BOOTSTRAP.json');reps={};cells=0
    for a,metrics in bb['metrics'].items():
        reps[a]={}
        for k,result in metrics.items():
            if result.get('missing'):continue
            v=np.array([by[a,t][k] for t in trials],dtype=float);fun=np.mean if k=='joint' else np.median;rep=fun(v[ix],axis=1);reps[a][k]=rep
            assert float(fun(v))==result['estimate'] and np.quantile(rep,[.025,.975]).tolist()==result['bootstrap95'];cells+=1
    for contrast,metrics in bb['paired'].items():
        a,b=contrast.split('_minus_')
        for k,result in metrics.items():
            assert result['estimate']==bb['metrics'][a][k]['estimate']-bb['metrics'][b][k]['estimate']
            assert result['bootstrap95']==np.quantile(reps[a][k]-reps[b][k],[.025,.975]).tolist();cells+=1
    # Retain the rehearsal aggregate under a distinct name from its metadata.
    rehearsal=finalizer(rows(GEN/'rehearsal_scores.jsonl'),[]);save('REHEARSAL_FINALIZED.json',rehearsal)
    save('CLOSEOUT_CORRECTIONS.json',dict(scientific_settings_changed=False,corrections=[dict(issue='Stage0 reused REHEARSAL.json for rehearsal metadata after the aggregate was exercised in memory and through all serialized fixtures.',resolution='REHEARSAL_FINALIZED.json now retains the aggregate reconstructed from the unchanged sealed rehearsal score stream.',scientific_effect='None; packet/score bytes, all rehearsed branches, thresholds, draws and verdict are unchanged.')]))
    # Exact copies of executed dependency bytes are archived locally as well.
    mapping={'source_factory426.cjs':ROOT/'results/marathon22_s2_late_returns_20261030/source.cjs','counters426.py':ROOT/'results/canonical_saved_card_census_20261029/counters.py','primary_detector426.cjs':ROOT/'results/canonical_saved_card_census_20261029/detector.cjs','independent_detector426.cjs':ROOT/'results/structure_floor_corruption_sensitivity_20261029/detector_282.cjs'}
    copies=[]
    for name,src0 in mapping.items():
        p=OUT/name;p.write_bytes(src0.read_bytes());assert p.read_bytes()==src0.read_bytes();copies.append(dict(executed_dependency=pin(src0),exact_copy=pin(p)))
    save('DEPENDENCY_COPIES.json',dict(status='PASS',scope='Scientific execution used these exact pinned historical bytes at their original module paths for relative-import resolution; the additional local copies are byte-identical archives, not changed adapters.',copies=copies))
    save('CLOSEOUT_REPLAY.json',dict(status='PASS',all_pilot_packet_bytes_identical=True,all_pilot_score_bytes_identical=True,pilot_records=len(qq),pilot_originals=val['originals'],pilot_nulls=val['nulls'],physical_characters=val['physical_characters'],independent_return_triangle_detector_packets=len(qq),bootstrap_numeric_cells=cells,bootstrap_indices_seed_replayed=True,toy_bytes_identical=True,toy_arity_three_groups=12000000,toy_fork_pairs=36000000,toy_physical_ticks=sum(c['physical_ticks'] for cs in read('TOY.json')['cells'].values() for c in cs),pins=[pin(dst),pin(sp),pin(GEN/'toy_replay.json')]))
    manifest=[pin(p) for p in sorted(GEN.rglob('*')) if p.is_file() and p.name!='closeout.log']
    save('GENERATED_MANIFEST.json',dict(files=manifest,total_bytes=sum(p['bytes'] for p in manifest),scope='Owned generated directory only; bulk streams/binaries/cache are ignored and not committed. Active closeout.log is excluded until the final closed-log inventory.'))
    checkpins();checkpins('SAMPLER_SEAL.json');checkpins('EXECUTION_SEAL.json');checkpins('TOY_LAW_SEAL.json')
    save('CLOSEOUT.json',dict(status='PASS',verdict=read('VERDICT.json')['verdict'],original_arm_group_packets=176,unique_matched_source_groups=8,matched_null_packets=176,physical_characters=val['physical_characters'],readable_unknown_text=False,main_groups=0,main_reason='Frozen pilot advancement has no eligible cell.',clock=clock('closeout complete'),owner_gate_credit=0,installs=0,workers=1,threads=1,shared_ledgers_edited=False,ignored_bulk_manifest=pin(OUT/'GENERATED_MANIFEST.json')))
    from delivery426 import deliver
    deliver()
    assert clock('closeout cap check')-begin<1200
if __name__=='__main__':main()
