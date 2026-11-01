print('STEP836_DELIVERY_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import os,sys,signal,json,hashlib,subprocess,time,resource,math
from pathlib import Path
from datetime import datetime,timezone
signal.alarm(0)
signal.setitimer(signal.ITIMER_REAL,0)
D=Path(__file__).resolve().parent
ROOT=D.parents[1]
G=D/'generated'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'))
for n in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','BLIS_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[n]='1'
MODE=sys.argv[1]
START=time.process_time()
BEFORE=resource.getrusage(resource.RUSAGE_CHILDREN)
def write(p,x):
    p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def read(p):
    return json.loads(p.read_text())
def git(*args):
    return subprocess.check_output(['git','-c','gc.auto=0','-c','maintenance.auto=false',
                                    '-c','pack.threads=1','-c','index.threads=1',*args],cwd=ROOT)
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
try:
    if MODE=='pins':
        original='07dcbbdb'
        freeze=git('rev-parse',original).decode().strip()
        raw=git('cat-file','commit',freeze)
        (D/'FREEZE_ORIGINAL.txt').write_bytes(freeze.encode()+b'\n'+raw)
        names=('PROOF.md','PROTOCOL.md','science.py','worker.py','supervise.py','REPRODUCE.md')
        pins={}
        for name in names:
            rel=str((D/name).relative_to(ROOT))
            data=git('show',freeze+':'+rel)
            assert data==(D/name).read_bytes(),name
            pins[name]={**pin(data),'git_blob':git('rev-parse',freeze+':'+rel).decode().strip()}
        boot=ROOT/'results/prefix_acceptance_normalizer_20261101/boot754.py'
        bootrel=str(boot.relative_to(ROOT))
        assert boot.read_bytes()==git('show',freeze+':'+bootrel)
        write(D/'FROZEN_PINS.json',{'original_freeze':freeze,
              'original_utc':git('show','-s','--format=%cI',freeze).decode().strip(),
              'sources':pins,'bootstrap':pin(boot.read_bytes())})
    elif MODE=='summary':
        rebuild=read(D/'REBUILD.json')
        main=G/'rebuild_B'
        cat=read(main/'CATALOGUE.json')
        rows=[]
        for cell in cat:
            rows.append({'n':cell['n'],'a':cell['a'],'j':cell['j'],
                         'rows':len(cell['rows']),
                         'zero_rows':sum(v==0 for s,t,v in cell['rows']),
                         'assignment_total':sum(v for s,t,v in cell['rows'])})
        write(D/'COUNTS.json',{'transitions':rows,'recurrence':rebuild['recurrence'],
              'physical_summary':rebuild['physical_summary'],'semantic_bytes':rebuild['total_bytes']})
        stages={p.stem:read(p) for p in sorted(D.glob('STAGE_*.json'))}
        counters={}
        for stage in stages.values():
            for k,v in stage['counters'].items():
                counters[k]=counters.get(k,0)+v
        assert counters['physical_encode_reencode_rows']==27648
        # All shortened/failed reports pay the complete frozen audit charge.
        write(D/'ACCOUNTING.json',{'actual_arithmetic_counters':counters,
             'physical_encode_reencode_rows':27648,'full_consumer_routes':21,
             'conservative_consumer_physical_rows':48384,'inclusive_physical_rows':76032,
             'physical_row_cap':100000,'assignment_equivalent_charge':16242,
             'A_actual_ordered_tuples':counters['A_tuple_assignments'],
             'B_IE_terms':counters['B_IE_terms'],'report_occurrences':42,
             'transition_row_occurrences':42*592,'recurrence_row_occurrences':42*20,
             'physical_vector_row_occurrences_upper':42*256,
             'physical_query_cell_occurrences_upper':42*2304,
             'function_summary_occurrences_upper':42*(128+64),
             'notes':'Full-route audit charged even on parser rejection; arithmetic is separate from physical encoding. Function-summary serialization is counted, not another encoding.'})
        runtime=[json.loads(x) for x in (D/'RUNTIME.jsonl').read_text().splitlines()]
        handles=[h for r in runtime for h in r['handles']]
        assert len(handles)==6 and all(h['collected'] for h in handles)
        write(D/'RUNTIME_SUMMARY.json',{'measured_supervisor_and_science_cpu':sum(r['measured_inclusive_cpu'] for r in runtime),
            'science_probe_handles':len(handles),'all_collected':True,
            'stalls':sum(h.get('startup_stall',False) for h in handles),'relaunches':sum(h['attempt']>0 for h in handles),
            'unintended_worker_failures':sum(h['returncode']!=0 and not h.get('probe',False) for h in handles),
            'preparation_tools_admin_git_delivery_cpu_reserve':200,'handle_tails':12,'exit_tail':2,
            'conservative_final_cpu_bound':230,'cpu_cap':600,'clock_start':'2026-11-01T15:35:43Z',
            'science_cutoff':'2026-11-01T18:05:43Z','hard_deadline':'2026-11-01T18:35:43Z',
            'administrative_children':'All synchronously awaited; CPU covered by200 reserve plus separately measured administrative log.'})
        print(json.dumps({'transition_summary':rows,'recurrences':[{
            k:r[k] for k in ('n','a','l','p_support','f_support','spectrum','entropy_log2j_coefficient')}
            for r in rebuild['recurrence']],'arithmetic':counters}),flush=True)
    elif MODE=='history':
        assert (D/'REBUILD.json').exists()
        allow=('notes/CAUSAL_KEY_JOINTLAW_REDTEAM_20261101.md',
               'results/causal_key_jointlaw_redteam_20261101/REBUILD.json',
               'results/causal_key_jointlaw_redteam_20261101/CONTROLS.json',
               'results/causal_key_jointlaw_redteam_20261101/PILOT.json')
        hist={}
        pins={}
        for rel in allow:
            data=git('show','HEAD:'+rel)
            hist[rel]=data
            pins[rel]={**pin(data),'blob':git('rev-parse','HEAD:'+rel).decode().strip()}
        old=json.loads(hist[allow[1]])
        new=read(D/'REBUILD.json')
        ps=new['physical_summary']
        assert old['support']['sizes']==[ps['P']['support'],ps['F']['support']]==[128,64]
        assert old['support']['duplicate_multiplicities']=={'P':{'1':128},'F':{'2':64}}
        assert ps['P']['multiplicity_spectrum']==[[1,128]] and ps['F']['multiplicity_spectrum']==[[2,64]]
        assert old['support']['f_only']==ps['inclusion']['f_only']==0
        assert old['support']['p_only']==ps['inclusion']['p_only']==64
        assert old['support']['entropy_bits']=={'P':7.0,'F':6.0}
        note=hist[allow[0]].decode()
        assert 'shared_split' in note and 'CONTROL_ROUTE_ORDER' in note
        write(D/'HISTORICAL_COMPARISON.json',{'pass':True,'allowlisted_committed_files':pins,
              'support':[128,64],'multiplicity':{'P':[[1,128]],'F':[[2,64]]},
              'entropy_bits':{'P':7,'F':6},'inclusion':{'f_only':0,'p_only':64},
              'pair_law_retest':False,'historical_generated_access':False,
              'preserved':'834 shared_split handled semantic exception; no later physical pair-law credit. Separate successful law-only pilot remains separate.829 original CONTROL_ROUTE_ORDER failure and pre-pilot reseal remain historical; no retrospective repair.835 ALIAS_SCOPED/QUALIFIED_PARTIAL; full-pilot-faults NOT_RUN. Cadence completed834,next839;836 extension earns no cadence.'})
    elif MODE=='fold_ready':
        # Administrative handoff only; never read the other lane's scientific
        # result directory, ignored bulk or running outputs.
        p=ROOT/'notes/pending/step838_IDEAS_ROWS.md'
        data=p.read_bytes()
        receipt={**pin(data),'path':str(p.relative_to(ROOT)),
                 'git_blob':git('rev-parse','HEAD:'+str(p.relative_to(ROOT))).decode().strip(),
                 'ready_commit':'f893afd0','administrative_only':True,
                 'scientific_dependency':False,'running_output_access':False,
                 'link_normalization':'../MARATHON46_20261101.md -> MARATHON46_20261101.md'}
        ledger=ROOT/'notes/IDEAS.md'
        marker='## Previous daily summary — November 1, 2026, step833'
        text=ledger.read_text()
        assert marker in text
        fold='### Ready step838 handoff folded administratively after delivery rebase\n\n'
        fold+='Only the committed ready pending handoff was read; no step838 scientific output or running process was accessed. Its required-pilot failure and no-cadence verdict are preserved without replay or repair.\n\n'
        fold+='<!-- step836 fold step838_IDEAS_ROWS.md sha256='+receipt['sha256']+'; relative report link normalized for IDEAS -->\n\n'
        fold+=data.decode().replace('../MARATHON46_20261101.md','MARATHON46_20261101.md')+'\n'
        ledger.write_text(text.replace(marker,fold+marker,1))
        write(D/'READY_FOLD.json',receipt)
        p.unlink()
    elif MODE=='lineage':
        pins=read(D/'FROZEN_PINS.json')
        current='4bdf0e78'
        lineage={}
        for name,p in pins['sources'].items():
            rel=str((D/name).relative_to(ROOT))
            blob=git('rev-parse',current+':'+rel).decode().strip()
            assert blob==p['git_blob'],name
            assert pin((D/name).read_bytes())=={k:p[k] for k in ('bytes','sha256')}
            lineage[name]=blob
        write(D/'REBASE_LINEAGE.json',{'onto':'f893afd0',
              'original_freeze':pins['original_freeze'],
              'rebased_freeze':git('rev-parse',current).decode().strip(),
              'original_delivery':'117a703f','rebased_delivery':'6b1aa6f4',
              'source_blobs_unchanged':lineage,
              'original_utc_and_raw_commit_retained':True,
              'rebase_scientific_repair':False})
    elif MODE=='manifest':
        files={str(p.relative_to(D)):pin(p.read_bytes()) for p in sorted(G.rglob('*')) if p.is_file()}
        write(D/'GENERATED_MANIFEST.json',{'files':files,'files_count':len(files),
              'total_bytes':sum(v['bytes'] for v in files.values()),'bulk_ignored':True})
    elif MODE=='checks':
        pins=read(D/'FROZEN_PINS.json')
        for name,p in pins['sources'].items():
            assert pin((D/name).read_bytes())=={k:p[k] for k in ('bytes','sha256')},name
        for folder in ('main_A','rebuild_B'):
            for name,p in read(G/folder/'SEALED.json').items():
                assert pin((G/folder/name).read_bytes())==p,(folder,name)
        for name,p in read(D/'GENERATED_MANIFEST.json')['files'].items():
            assert pin((D/name).read_bytes())==p,name
        commands=[['/Users/vycdev/eyeloop/venv/bin/python','-I','-S','-B',
                   str(ROOT/'results/prefix_acceptance_normalizer_20261101/boot754.py'),
                   str(ROOT/'scripts/check_artifact_budget.py')],
                  ['/Users/vycdev/eyeloop/venv/bin/python','-I','-S','-B',
                   str(ROOT/'results/prefix_acceptance_normalizer_20261101/boot754.py'),
                   str(ROOT/'scripts/build_research_map.py'),'--check'],
                  ['node',str(ROOT/'tests/test_research_map.cjs')]]
        receipts=[]
        for cmd in commands:
            p=subprocess.run(cmd,cwd=ROOT,capture_output=True,text=True,env=os.environ.copy())
            receipts.append({'command':cmd,'returncode':p.returncode,'stdout':p.stdout,'stderr':p.stderr})
            assert p.returncode==0,receipts[-1]
        write(D/'DELIVERY_CHECKS.json',{'pass':True,'source_and_output_and_manifest_pins':True,'checks':receipts,
              'scientific_rerun':False})
    else:
        raise ValueError(MODE)
finally:
    after=resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu=time.process_time()-START+after.ru_utime+after.ru_stime-BEFORE.ru_utime-BEFORE.ru_stime
    with (D/'ADMIN_RUNTIME.jsonl').open('a') as f:
        f.write(json.dumps({'mode':MODE,'utc':datetime.now(timezone.utc).isoformat(),'inclusive_admin_cpu':cpu})+'\n')
