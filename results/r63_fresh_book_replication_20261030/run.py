"""Serial pilot/main controller; exact quota, cap and missing-data preservation."""
from common import *
import collections,subprocess,sys,time
import instrument as I
import audit_instrument as A
import physical as P
import report as R
import rebuild

def generate(mode,jobs_path,dest):
    check(mode+'_generation_before');t=time.monotonic()
    with (dest.parent/(dest.name+'.log')).open('x') as log:
        p=subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'worker.cjs'),mode,str(jobs_path),str(dest),str(DEADLINE-1500)],
            env={**os.environ,'UV_THREADPOOL_SIZE':'1'},stdout=log,stderr=subprocess.STDOUT,timeout=max(1,DEADLINE-1500-time.time()))
    if p.returncode:raise RuntimeError(f'own {mode} worker exit{p.returncode}; see{dest.name}.log')
    elapsed=time.monotonic()-t;stamp(mode+'_generation_checkpoint',seconds=elapsed);return elapsed

def counters_and_physical(mode,dest):
    check(mode+'_counters_before');timing={};t=time.monotonic();identities={}
    for p in lines(dest/'packets.jsonl'):
        assert I.digest(p['pt'])==p['source_hash'] and I.digest(p['key'])==p['key_hash']
        assert list(map(len,p['pt']))==list(map(len,p['S']))==get(D/'PROTOCOL.json')['lengths']
        uid=f"{p['trial']}:{p['id']}";assert uid not in identities
        identities[uid]=dict(source_hash=p['source_hash'],key_hash=p['key_hash'],deck_hash=I.digest(p['key']['deck']),core_hash=p['core_hash'])
    put(dest/'identities.json',identities);timing['load_hash_identity_seconds']=time.monotonic()-t
    rows=[];counter_seconds=physical_seconds=0;characters=0
    with (dest/'rows.jsonl').open('x') as f:
        for index,p in enumerate(lines(dest/'packets.jsonl')):
            t=time.monotonic();row=I.measure(p);assert (row['lag_hits'],row['lag_opportunities'])==I.raw_lags_audit(p['S']);counter_seconds+=time.monotonic()-t
            t=time.monotonic();characters+=P.verify(p);physical_seconds+=time.monotonic()-t
            rows.append(row);f.write(json.dumps(row,separators=(',',':'))+'\n')
            if (index+1)%256==0:stamp(mode+'_physical_progress',packets=index+1);print(mode,'original packets',index+1,flush=True)
    put(dest/'rows.json',rows);timing.update(counter_seconds=counter_seconds,all_original_physical_seconds=physical_seconds,physical_characters_each_direction=characters,original_packets=len(rows))
    stamp(mode+'_counters_and_physical_checkpoint',**timing);return rows,identities,timing

def regenerate(mode,jobs,original_path,parent):
    check(mode+'_regeneration_before');t=time.monotonic();target=parent/'seed_regeneration';target.mkdir();put(target/'jobs.json',jobs)
    seconds=generate('regeneration',target/'jobs.json',target/'packets.jsonl')
    ids={(j['trial'],a) for j in jobs for a in ARMS};expected={(p['trial'],p['id']):p for p in lines(original_path) if (p['trial'],p['id']) in ids}
    made=list(lines(target/'packets.jsonl'));assert len(made)==len(ids)==len(expected)
    for p in made:
        assert p==expected[p['trial'],p['id']],'full-object seed mismatch'
        P.verify(p)
    return dict(status='PASS',blocks=len(jobs),objects=len(made),packet_ids=[[p['trial'],p['id']] for p in made],initially_empty_storage=True,full_object_equality=True,seconds=time.monotonic()-t,generation_seconds=seconds)

def main_pilot():
    check('pilot_before');assert get(D/'CONTROLS.json')['status']==get(D/'POWER.json')['status']==get(D/'REFERENCE_AUTHENTICATION.json')['status']==get(D/'INDEPENDENT_REHEARSAL.json')['status']=='PASS'
    assert all(a['status']=='SUCCESS' for a in lines(G/'adapter_precheck/packets.jsonl.attempts.jsonl'))
    # Seal the exact generator/reducers/consumer before natural pilot outcomes.
    names=['PROTOCOL.json','BIBLIOGRAPHY.json','FACTORY_ADAPTER.json','worker.cjs','instrument.py','audit_instrument.py','physical.py','report.py','rebuild.py','run.py','EXPECTED_CONTROLS.json','CONTROLS.json','POWER.json']
    put(D/'INSTRUMENT_FREEZE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),pins=[dict(path=n,sha256=sha(D/n),bytes=(D/n).stat().st_size) for n in names],
        factory_copies=[dict(path=str(p.relative_to(G/'factory')),sha256=sha(p),bytes=p.stat().st_size) for p in sorted((G/'factory').rglob('*')) if p.is_file() and '/public/' not in str(p)],natural_pilot_does_not_select_effect=True))
    dest=G/'pilot';gen=generate('pilot',dest/'jobs.json',dest/'packets.jsonl');rows,identities,timing=counters_and_physical('pilot',dest)
    plan=get(dest/'jobs.json');assert len(rows)==64 and len(plan)==32
    put(dest/'plan.json',plan);t=time.monotonic();tab,boot,arrays=R.write(rows,plan,identities,dest);timing['full_pilot_report_seconds']=time.monotonic()-t
    t=time.monotonic();audit=[]
    for p in lines(dest/'packets.jsonl'):
        got=A.measure(p['S'],p['H']);saved=next(r for r in rows if (r['trial'],r['id'])==(p['trial'],p['id']))
        for k,v in got.items():assert saved[k]==v,(p['trial'],p['id'],k)
        audit.append([p['trial'],p['id']])
    timing['independent_graph_and_lag64_seconds']=time.monotonic()-t
    slow=[];packets=list(lines(dest/'packets.jsonl'))
    for lang in ('en','fi'):
        for arm in ARMS:
            p=next(p for p in packets if p['language']==lang and p['id']==arm);t=time.monotonic();h=I.slow_discover(p['S']);assert h==p['H'];slow.append(dict(trial=p['trial'],id=p['id'],seconds=time.monotonic()-t))
    timing['slow_discovery4_seconds']=sum(x['seconds'] for x in slow)
    seed_jobs=[next(j for j in plan if j['language']==l) for l in ('en','fi')];regen=regenerate('pilot',seed_jobs,dest/'packets.jsonl',dest)
    t=time.monotonic();rebuilt=rebuild.audit(dest);timing['independent_full_report_seconds']=time.monotonic()-t
    attempts=list(lines(dest/'packets.jsonl.attempts.jsonl'));assert all(x['status']=='SUCCESS' for x in attempts)
    discovery=sum(x['discovery_recheck_seconds'] for x in attempts)
    forecast=dict(source_key_encoder_canonical_discovery_and_IO=gen*32,
                  load_hash_identity=timing['load_hash_identity_seconds']*32,
                  own_counters=timing['counter_seconds']*32,
                  all_original_physical=timing['all_original_physical_seconds']*32,
                  independent_slow32=timing['slow_discovery4_seconds']*8,
                  independent_graph32=timing['independent_graph_and_lag64_seconds']/2,
                  true_seed_regeneration8=regen['seconds']*4,
                  main_reference_bootstrap_and_report=4*get(D/'CONTROLS.json')['seconds'],
                  independent_full_rebuild=4*get(D/'INDEPENDENT_REHEARSAL.json')['seconds'],
                  independent_additional_checks_and_manifest=120)
    remaining=DEADLINE-time.time();required=2*sum(forecast.values())+1500;assert required<remaining,('forecast cannot fit',required,remaining)
    receipt=dict(status='PASS',blocks=32,originals=64,excluded=True,natural_C5={a:tab['full']['arms'][a]['C5'] for a in ARMS},natural_J5={a:tab['full']['arms'][a]['J5'] for a in ARMS},
        release='instruments/power/runtime only; natural corner counts never select books, tune parameters or stop weak effect',
        generation_seconds=gen,separately_timed_discovery64_seconds=discovery,source_adaptation_download_seconds=get(D/'BIBLIOGRAPHY.json')['seconds'],timing=timing,independent_graph_packets=audit,slow=slow,regeneration=regen,independent_report=rebuilt,
        remaining_forecast=forecast,twice_forecast_plus1500_reserve=required,remaining_cap_seconds=remaining)
    put(D/'PILOT.json',R.rounded(receipt));stamp('pilot_checkpoint',forecast_required=required,remaining=remaining);print('PILOT PASS',required,'<',remaining,flush=True)

def main_run():
    check('main_before');pilot=get(D/'PILOT.json');assert pilot['status']=='PASS'
    for pin in get(D/'INSTRUMENT_FREEZE.json')['pins']:assert sha(D/pin['path'])==pin['sha256'],pin
    dest=G/'main';gen=generate('main',dest/'jobs.json',dest/'packets.jsonl');rows,identities,timing=counters_and_physical('main',dest)
    plan=get(dest/'jobs.json');assert len(plan)==1024
    put(dest/'plan.json',plan);t=time.monotonic();tab,boot,arrays=R.write(rows,plan,identities,dest);timing['main_report_bootstrap_seconds']=time.monotonic()-t
    t=time.monotonic();book=R.book_sensitivity(rows,plan,identities);timing['book_sensitivity_seconds']=time.monotonic()-t
    put(D/'BOOK_SENSITIVITY.json',R.rounded(book))
    attempts=list(lines(dest/'packets.jsonl.attempts.jsonl'));success=[x for x in attempts if x['status']=='SUCCESS'];failed=[x for x in attempts if x['status']!='SUCCESS']
    allocation={}
    for language,bookid in sorted({(j['language'],j['book']) for j in plan}):
        aa=[x for x in attempts if (x['language'],x['book'])==(language,bookid)];ss=[x for x in aa if x['status']=='SUCCESS']
        allocation[str(bookid)]=dict(language=language,planned=sum((j['language'],j['book'])==(language,bookid) for j in plan),attempted=len(aa),successful_pairs=len(ss),missing=len(aa)-len(ss),source_construction_attempts=sum(x['structural_attempts'] for x in ss),
            source_rejections={reason:sum(x['source_rejections'].get(reason,0) for x in ss) for reason in ('opening_tree','doubles')},TC_key_letter_attempts=sum(sum(x['key_attempts']) for x in ss),RA12_core_letter_attempts=sum(sum(x['core_attempts']) for x in ss))
    put(D/'ALLOCATION.json',dict(status='COMPLETE' if len(success)==1024 else 'INCOMPLETE',planned=1024,attempted=len(attempts),successful_pairs=len(success),successful_originals=len(rows),missing_pairs=len(failed),source_or_key_caps=sum('cap' in x.get('error','') for x in failed),failures=failed,books=allocation,
        missing_fraction_exact95=R.probability_interval(len(failed),1024),zero_adjacent_double_packet_fraction_exact95=R.probability_interval(sum(r['doubles']>0 for r in rows),len(rows)),
        unknown_closure_fraction_exact95=R.probability_interval(sum(r['closure_status']=='UNKNOWN' for r in rows),len(rows))))
    for name in ('TABLES.json','BOOTSTRAP.json','TABLES.md'):(D/name).write_bytes((dest/name).read_bytes())
    put(D/'MAIN.json',dict(status=tab['status'],generation_seconds=gen,timing=timing,blocks=tab['full']['n'],originals=len(rows),no_eye_access=True))
    stamp('main_checkpoint',blocks=tab['full']['n'],originals=len(rows));print('MAIN',tab['full']['states'],tab['full']['equal_language_book_difference'],flush=True)

if __name__=='__main__':
    if sys.argv[1]=='pilot':main_pilot()
    elif sys.argv[1]=='main':main_run()
    else:raise ValueError(sys.argv[1])
