from common723 import *
import subprocess,collections,traceback,shutil
import reducers723 as P
import audit723 as A
import report723 as R
import reconstruct723 as V
def worker(stage,allocation):
    clock(stage+'_generation_before');g=G/stage;g.mkdir(exist_ok=False);save(g/'jobs.json',allocation);t=time.monotonic()
    with (g/'worker.log').open('w') as f:
        subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'worker723.cjs'),str(g/'jobs.json'),str(g/'packets.jsonl'),str(START.timestamp()+CAP-RESERVE)],env=env(),cwd=ROOT,stdout=f,stderr=subprocess.STDOUT,check=True,timeout=clock(stage+'_worker_clock')-RESERVE)
    seconds=time.monotonic()-t;clock(stage+'_generation_checkpoint');return g,seconds
def score_file(g):
    clock(g.name+'_measurement_before');t=time.monotonic();count=0;routecount=0
    with (g/'rows.jsonl').open('w') as f:
        for p in rows(g/'packets.jsonl'):
            v=P.score(p)
            if not p.get('FAIL'):
                A.compare(v,A.lag(p['S']),('raw_hits','raw_opportunities','counts','opportunities','first_counts','risk_counts','S2','E8','P8'));gp=P.graph(p['S'],p['H']);assert gp==A.bfs(p['S'],p['H']);routecount+=1
            f.write(canonical(v));count+=1
    seconds=time.monotonic()-t;clock(g.name+'_measurement_checkpoint');return seconds,dict(rows=count,two_graph_and_raw_routes=routecount)
def physical_file(g):
    clock(g.name+'_physical_before');t=time.monotonic();originals=nulls=characters=nullcharacters=failures=0;parents={}
    for p in rows(g/'packets.jsonl'):
        if p.get('FAIL'):failures+=1;continue
        if p['id'].endswith('_NULL'):nullcharacters+=A.nullcheck(p,parents[p['block'],p['parent_id']]);nulls+=1
        else:
            characters+=A.physical(p);originals+=1;parents[p['block'],p['id']]=p
        # Keep at most the current source block in memory.
        for k in list(parents):
            if k[0]!=p['block']:del parents[k]
    seconds=time.monotonic()-t;clock(g.name+'_physical_checkpoint');return seconds,dict(originals=originals,nulls=nulls,original_characters_each_direction=characters,null_characters=nullcharacters,failed=failures)
def slow_file(g,selected):
    clock(g.name+'_slow_before');t=time.monotonic();scored={(r['block'],r['id']):r for r in rows(g/'rows.jsonl')};objects=0;failures=0
    for p in rows(g/'packets.jsonl'):
        if p['block'] not in selected:continue
        if p.get('FAIL'):failures+=1;continue
        H=A.slow_discover(p['S']);assert H==p['H'],('slow discovery',p['block'],p['id'])
        v=scored[p['block'],p['id']];A.compare(v,A.floor_scan(p['S'],H),('passages','extras','closures','closure_status','noncommuting','triangle_agreements','triangle_failures','max_offsets'));A.compare(v,A.card(p['S'],H),H_ORDER);assert P.graph(p['S'],H)==A.bfs(p['S'],H);objects+=1
    seconds=time.monotonic()-t;clock(g.name+'_slow_checkpoint');return seconds,dict(objects=objects,failed=failures,distinct_blocks=len(selected),all_16_H=True)
def regenerate(g,allocation,selected):
    clock(g.name+'_seed_rebuild_before');t=time.monotonic();dest=g/'empty_seed_rebuild';dest.mkdir(exist_ok=False);jobs=[q for q in allocation if q['block'] in selected];save(dest/'jobs.json',jobs)
    with (dest/'worker.log').open('w') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'worker723.cjs'),str(dest/'jobs.json'),str(dest/'packets.jsonl'),str(START.timestamp()+CAP-RESERVE)],check=True,env=env(),cwd=ROOT,stdout=f,stderr=subprocess.STDOUT,timeout=clock(g.name+'_seed_worker_clock')-RESERVE)
    expected={(p['block'],p['id']):p for p in rows(g/'packets.jsonl') if p['block'] in selected};objects=0
    for p in rows(dest/'packets.jsonl'):
        old=expected.pop((p['block'],p['id']));assert canonical(p)==canonical(old),('full seed object',p['block'],p['id']);objects+=1
    assert not expected;seconds=time.monotonic()-t;clock(g.name+'_seed_rebuild_checkpoint');return seconds,dict(blocks=len(jobs),objects=objects,full_source_key_prototype_ciphertext_maps=True,empty_storage=str(dest))
def report(g,allocation,bootstrap=True):
    clock(g.name+'_report_before');t=time.monotonic();rs=list(rows(g/'rows.jsonl'));target=load(D/'PUBLISHED_H.json');z=R.write(rs,allocation,target,g/'report');write_seconds=time.monotonic()-t
    t=time.monotonic();V.write(rs,allocation,target,g/'independent_report');V.compare_files(g/'report',g/'independent_report');rebuild_seconds=time.monotonic()-t
    bootseconds=0
    if bootstrap:
        clock(g.name+'_bootstrap_before');t=time.monotonic();a=R.bootstrap(rs,allocation,g/'BOOTSTRAP.json');b=V.independent_bootstrap(rs,allocation,g/'INDEPENDENT_BOOTSTRAP.json');assert canonical(a)==canonical(b);bootseconds=time.monotonic()-t
    clock(g.name+'_report_checkpoint');return dict(write_seconds=write_seconds,independent_report_seconds=rebuild_seconds,bootstrap_both_seconds=bootseconds),z
def pilot():
    import sys
    clock('complete_pilot_before');assert load(D/'H_INSTRUMENT.json')['status']=='PASS';assert load(D/'SENSITIVITY.json')['status']=='PASS';assert load(D/'PIPELINE_CONTROLS.json')['status']=='PASS'
    repaired='--allocation-repair-1' in sys.argv
    allocation=load(D/('PILOT_ALLOCATION_REPAIR1.json' if repaired else 'PILOT_ALLOCATION.json'));assert {a['source_book_index'] for a in allocation}==set(range(9)),'pilot book coverage'
    assert {(a['language'],a['replica']) for a in allocation}=={(l,r) for l in ('en','fi') for r in range(4)}
    t=time.monotonic();g,gentime=worker('pilot_repair1' if repaired else 'pilot',allocation);mt,mc=score_file(g);pt,pc=physical_file(g);st,sc=slow_file(g,{a['block'] for a in allocation})
    selected=[]
    for lang in ('en','fi'):
        for rep in range(4):selected.append(next(a['block'] for a in allocation if a['language']==lang and a['replica']==rep))
    rt,rc=regenerate(g,allocation,selected);reporttimes,z=report(g,allocation)
    # Include a complete compact-delivery/manifest writer rehearsal. The final
    # report has the same adapters and a much larger reserved delivery window.
    dt=time.monotonic();save(g/'delivery_rehearsal.json',dict(summary=z,files=[pin(g/n) for n in ('packets.jsonl','rows.jsonl','BOOTSTRAP.json')]));delivery_seconds=time.monotonic()-dt
    fullboot=load(D/'PIPELINE_CONTROLS.json')['rehearsal_bootstrap_primary_and_independent_seconds'];remaining=clock('runtime_forecast_before')
    components=dict(generation=gentime*4096/32,counters_graph_raw_H=mt*10240/128,all_original_physical=pt*8192/max(1,pc['originals']),slow64=st*64/max(1,sc['objects']),seed32=rt*32/max(1,rc['objects']),report_and_reconstruction=(reporttimes['write_seconds']+reporttimes['independent_report_seconds'])*4096/32,bootstrap_2000_and_independent=max(fullboot,reporttimes['bootstrap_both_seconds']),delivery_rehearsal=delivery_seconds*4096/32)
    # physical timing includes64 null checks in addition to64 originals; scaling
    # by original count deliberately overestimates the final null allocation.
    forecast=sum(components.values());fits=2*forecast+RESERVE<remaining
    save(D/'PILOT.json',dict(status='PASS',stage=g.name,excluded_blocks=32,language=dict(en=16,fi=16),all_roles=mc['rows'],prototype_coverage=8,book_coverage=len({a['source_book_index'] for a in allocation}),generation_seconds=gentime,measurement_seconds=mt,physical_seconds=pt,physical=pc,slow_seconds=st,slow=sc,seed_seconds=rt,seed=rc,report_seconds=reporttimes,delivery_rehearsal_seconds=delivery_seconds,total_seconds=time.monotonic()-t,natural_counts_did_not_select_or_resize=True))
    save(D/'RUNTIME_GATE.json',dict(status='PASS' if fits else 'RUNTIME_LIMITED',measured_remaining_components=components,remaining_forecast_seconds=forecast,doubled_plus_reserve=2*forecast+RESERVE,remaining_seconds=remaining,reserve_seconds=RESERVE,allocation_unmodified=True))
    if not fits:raise TimeoutError('RUNTIME_LIMITED: doubled full-pipeline measured forecast plus reserve exceeds remaining cap')
    clock('complete_pilot_checkpoint')
def main():
    clock('main_before');assert load(D/'RUNTIME_GATE.json')['status']=='PASS';allocation=load(D/'ALLOCATION.json');save(D/'PRE_MAIN_SEAL.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name not in ('CLOCK.jsonl','PRE_MAIN_SEAL.json')]))
    g,gentime=worker('main',allocation);mt,mc=score_file(g);pt,pc=physical_file(g);audit=load(D/'AUDIT_IDS.json');st,sc=slow_file(g,set(audit['slow_16']));rt,rc=regenerate(g,allocation,set(audit['regenerate_8']));times,z=report(g,allocation)
    save(D/'VALIDATION.json',dict(status='PASS',generation_seconds=gentime,measurement_seconds=mt,measurements=mc,physical_seconds=pt,physical=pc,slow_seconds=st,slow=sc,seed_seconds=rt,seed=rc,reports=times,canonical_json_markdown_bootstrap_reconstruction=True,primitive_discrepancies=[]))
    for name in ('SUMMARY.json','TABLES.md','FEATURES.md'):shutil.copyfile(g/'report'/name,D/name)
    # Large uncertainty and per-stratum feature tables remain ignored; compact
    # summary receipts and hashes identify the exact full deliverable.
    save(D/'MAIN_COUNTS.json',{scope:{arm:{k:x[k] for k in ('allocated','completed','missing_rows','failed','corners','events','depth')} for arm,x in arms.items()} for scope,arms in z['scopes'].items() if scope in ('all','en','fi')})
    save(D/'MAIN_PAIRED.json',dict(paired=z['paired'],single_prototype_deletions=z['single_prototype_deletions']))
    save(D/'NUMERICAL_SEAL.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files=[pin(g/n) for n in ('packets.jsonl','rows.jsonl','BOOTSTRAP.json','INDEPENDENT_BOOTSTRAP.json')],compact=[pin(D/n) for n in ('SUMMARY.json','MAIN_COUNTS.json','MAIN_PAIRED.json','TABLES.md','FEATURES.md')]))
    clock('main_checkpoint')
if __name__=='__main__':
    import sys
    try:{'pilot':pilot,'main':main}[sys.argv[1]]()
    except Exception as e:
        save(D/('FAILURE_'+sys.argv[1]+'.json'),dict(error=repr(e),traceback=traceback.format_exc(),utc=datetime.datetime.now(datetime.timezone.utc).isoformat()));raise
