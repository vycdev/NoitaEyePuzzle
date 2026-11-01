import faulthandler
faulthandler.enable()
print('ENTRY step806 finite worker',flush=True)
import sys,json,time,hashlib,resource,math
from pathlib import Path
import historical806 as historical
import support806 as support
import separate806 as separate
import fixtures806 as factory
import tables806,tape806,mutants806,report806,validate806
D=Path(__file__).resolve().parent

def cpu():
    r=resource.getrusage(resource.RUSAGE_SELF);return r.ru_utime+r.ru_stime

def fixtures(directory,g,prob,source,rebuild=False):
    records=[];draws=0
    for f in factory.fixtures(separate.parameters if rebuild else g['params']):
        p=f['p'];x=f['text']
        assert json.dumps(p,sort_keys=True)==json.dumps(g['params'](p['n'],p['a']),sort_keys=True)
        backend=separate.recover if rebuild else support.member
        f['independent']=backend(p,x)
        f['minimum']=backend(p,x,minimum_only=True)
        if f['expected']:
            assert separate.literal(p,x,f['constructor_witness'])
            assert separate.literal(p,x,f['independent']['witness'])
            assert separate.literal(p,x,f['minimum']['witness'])
            draws+=tape806.replay(g['source'],p,x,f['constructor_witness'],True)
        elif 'pre_rejection_witness' in f.get('zero_certificate',{}):
            witness=f['zero_certificate']['pre_rejection_witness']
            assert separate.literal(p,x,witness,require_tree=False)
            draws+=tape806.replay(g['source'],p,x,witness,False)
        f['compiled']=historical.compiled(p,x,source)
        f['fixed_only']=historical.compiled(p,x,source,enabled=False)
        weight=prob(p,x)
        f['probability_positive']=weight>0
        f['probability_fraction']=[str(weight.numerator),str(weight.denominator)]
        assert f['expected']==f['independent']['member']==f['minimum']['member']==f['compiled']['member']==f['probability_positive']
        records.append(f)
    (directory/'records.json').write_text(json.dumps(records,sort_keys=True)+'\n')
    return records,draws

def run(mode):
    started=time.monotonic();c0=cpu();pt0=time.process_time()
    assert mode in ('pilot','main','rebuild')
    directory=D/'generated'/mode
    assert not directory.exists(), 'fresh empty owned storage required'
    directory.mkdir()
    consumed=sum(json.loads(line)['child_cpu_seconds'] for line in (D/'RUNTIME.jsonl').read_text().splitlines())
    cap=max(1,int(870-consumed));resource.setrlimit(resource.RLIMIT_CPU,(cap,cap))
    assert json.loads((D/'PREPILOT_CONTROLS.json').read_text())['passed']
    seals=json.loads((D/'PILOT_SEAL.json').read_text())
    for entry in seals['files']:
        assert hashlib.sha256((D/entry['path']).read_bytes()).hexdigest()==entry['sha256']
    g,prob,source=historical.load();extract_wall=time.monotonic()-started
    t0=time.monotonic();rows,local=tables806.local_tables();cold=time.monotonic()-t0
    assert separate.local_validate(rows)==local['counts']
    if mode=='pilot':
        t0=time.monotonic();rows2,local2=tables806.local_tables();warm=time.monotonic()-t0
        assert rows2==rows and local2==local
    else:warm=None
    (directory/'local.json').write_text(json.dumps({'rows':rows,'summary':local},sort_keys=True)+'\n')
    t0=time.monotonic();records,draws=fixtures(directory,g,prob,source,rebuild=mode=='rebuild');fixture_wall=time.monotonic()-t0
    faults,redundant=mutants806.controls(records,local,source)
    assert len(faults)==9
    mutants806.pipeline(records,local,faults+[redundant],directory/'fault_reports')
    for label in report806.LABELS:
        payload={'label':label,'records':records,'local':local,'claimed':report806.totals(records)}
        (directory/(label+'.json')).write_text(json.dumps(payload,sort_keys=True)+'\n')
        final=report806.finalize(json.loads(json.dumps(payload)))
        rendered=report806.render(final);parsed=report806.parse(rendered)
        assert validate806.validate(records,parsed,local['counts'],label)
        (directory/(label+'.md')).write_text(rendered)
        (directory/(label+'.parsed.json')).write_text(json.dumps(parsed,sort_keys=True)+'\n')
    weights=[math.log10(int(f['probability_fraction'][0]))-math.log10(int(f['probability_fraction'][1])) for f in records if f['kind']=='low_positive']
    elapsed=time.monotonic()-started;used=cpu()-c0;clockcpu=time.process_time()-pt0
    assert abs(used-clockcpu)<0.01
    result={'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'mode':mode,'counts':report806.totals(records),'local':local,'source_mutants_detected':len(faults),'redundant_isolated_prefix':redundant,'generator_draw_calls':draws,'wall_seconds':elapsed,'inclusive_worker_cpu_seconds':used,'process_clock_delta_seconds':clockcpu,'cpu_units':'seconds, ru_utime+ru_stime; worker spawns no descendants','extraction_wall_seconds':extract_wall,'cold_tables_wall_seconds':cold,'warm_tables_wall_seconds':warm,'fixtures_wall_seconds':fixture_wall,'low_positive_log10_weights':weights,'passed':True}
    if mode=='pilot':
        # Full measured fixture set, all cold/warm tables, extraction and sensitivity.
        # Conservative separate rebuild allowance: four full measured fixture passes.
        future_cpu=6*(used+extract_wall)+30
        cpu_so_far=consumed+cpu()+10
        # UTC arithmetic independent of local timezone.
        import calendar
        remaining_wall=10800-(time.time()-calendar.timegm(time.strptime('2026-11-01 07:27:05','%Y-%m-%d %H:%M:%S')))
        result['forecast']={'factor':2,'future_cpu_allowance_seconds':future_cpu,'cpu_so_far_conservative_seconds':cpu_so_far,'twice_future_plus_used_seconds':cpu_so_far+2*future_cpu,'cpu_cap_seconds':900,'delivery_reserve_seconds':1800,'wall_needed_with_reserve_seconds':2*(future_cpu+elapsed)+1800,'wall_remaining_seconds':remaining_wall}
        assert cpu_so_far+2*future_cpu<900,'PILOT_TOO_SLOW CPU'
        assert 2*(future_cpu+elapsed)+1800<remaining_wall,'PILOT_TOO_SLOW wall'
    (D/(mode.upper()+'.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2),flush=True)

if __name__=='__main__':run(sys.argv[1])
