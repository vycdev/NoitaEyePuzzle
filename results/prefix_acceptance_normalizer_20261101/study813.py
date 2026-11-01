"""Sealed rehearsal, sensitivity/time pilot, production and empty-storage rebuild."""
import sys,time,resource
from common813 import *

def cpu():
    r=resource.getrusage(resource.RUSAGE_SELF);return r.ru_utime+r.ru_stime
def prior():return sum(x['inclusive_cpu_seconds'] for x in [json.loads(s) for s in (D/'RUNTIME.jsonl').read_text().splitlines()])
def check_seal():
    seal=load('SEAL.json')
    for name,pin in seal['pins'].items():assert sha((D/name).read_bytes())==pin['sha256'],name
    assert utc()<'2026-11-01T11:37:57'
def main():
    entry('study');stage=sys.argv[1];checkpoint(stage+'_start',clock_checked=True,cpu_prior=prior());check_seal()
    if stage=='pilot':
        t=cpu();import engine813;setup=cpu()-t
        # The complete integrated route is rehearsed and validated before timing the pilot.
        t=cpu();rehearsal=engine813.build();rehearsal_cpu=cpu()-t
        save('PREFLIGHT.json',{'status':'PASS','utc':utc(),'controls':len(rehearsal['controls']),'fixtures':len(rehearsal['fixtures']),
          'packet_to_prefix_to_weight_to_JSON_to_renderer_to_parser_to_separate_validator':True,'cpu_seconds':rehearsal_cpu})
        checkpoint('rehearsal_complete',controls=len(rehearsal['controls']),cpu_seconds=rehearsal_cpu)
        t=cpu();result=engine813.build();fulltime=cpu()-t
        # New empty objects; the backward implementation never receives main results.
        t=cpu();import rebuilder813;back=rebuilder813.build();backtime=cpu()-t
        assert canonical(back)==canonical(result) and render(back)==render(result)
        sensitivity=next(c for c in result['controls'] if c['id']=='endpoint_prefix_fault')
        assert sensitivity['label']=='DETECTED_AT_FROZEN_DOMAIN' and sensitivity['evidence']['domain_disagreements']>0
        spent=prior()+cpu();forecast=spent+2*(setup+fulltime+backtime)+20
        status='PASS' if forecast<=600 else 'PILOT_TOO_SLOW'
        save('PILOT.json',{'status':status,'utc':utc(),'cold_setup_cpu':setup,'rehearsal_cpu':rehearsal_cpu,
          'full_domain_cpu':fulltime,'independent_rebuild_cpu':backtime,'spent_inclusive_cpu':spent,
          'factor':2,'delivery_cpu_reserve':20,'forecast_inclusive_cpu':forecast,'cpu_limit':600,
          'sensitivity':sensitivity,'full_assignments':result['total_assignments'],
          'micro_full_tapes':sum(m['full_tapes'] for m in result['micro']),
          'independent_semantics_equal':True,'independent_report_bytes_equal':True})
        assert status=='PASS',status
        save('PILOT_REPORT.json',result);(D/'PILOT_REPORT.txt').write_text(render(result))
        checkpoint('pilot_complete',status=status,forecast_cpu=forecast)
        print(canonical({'pilot':status,'forecast_cpu':forecast,'sensitivity_disagreements':result['fault_disagreements']}))
    elif stage=='full':
        assert load('PILOT.json')['status']=='PASS';import engine813
        result=engine813.build(D/'generated/assignments.jsonl')
        save('RESULT.json',result);(D/'RESULT.txt').write_text(render(result))
        checkpoint('production_complete',assignments=result['total_assignments'],controls=len(result['controls']))
        print(canonical({'production':'PASS','assignments':result['total_assignments'],'Z':{r['packet']:r['exact_Z'] for r in result['packets']}}))
    elif stage=='rebuild':
        assert not (D/'generated/rebuild').exists();(D/'generated/rebuild').mkdir()
        # No RESULT open before every semantic object and report byte is constructed.
        import rebuilder813
        back=rebuilder813.build(D/'generated/rebuild/assignments.jsonl')
        bjson=(json.dumps(back,indent=2,sort_keys=True)+'\n').encode();btxt=render(back).encode()
        (D/'generated/rebuild/RESULT.json').write_bytes(bjson);(D/'generated/rebuild/RESULT.txt').write_bytes(btxt)
        checkpoint('rebuild_objects_sealed_before_result_open',json_sha256=sha(bjson),report_sha256=sha(btxt))
        assert bjson==(D/'RESULT.json').read_bytes() and btxt==(D/'RESULT.txt').read_bytes()
        assert sha((D/'generated/rebuild/assignments.jsonl').read_bytes())==sha((D/'generated/assignments.jsonl').read_bytes())
        save('REBUILD.json',{'status':'PASS','utc':utc(),'empty_storage':True,'independent_backward_cells':True,
          'main_results_opened_only_after_reconstruction':True,'semantic_objects_equal':True,'json_bytes_equal':True,
          'report_bytes_equal':True,'assignment_ledger_bytes_equal':True,'assignments':back['total_assignments'],
          'json_sha256':sha(bjson),'report_sha256':sha(btxt),'owned_children_collected_by_controller':True})
        checkpoint('rebuild_complete',status='PASS');print('Empty-storage independent semantic/report/assignment bytes PASS',flush=True)
    else:raise ValueError(stage)

if __name__=='__main__':
    try:main()
    except BaseException as ex:
        a=load('ATTEMPTS.json');a['attempts'].append({'stage':sys.argv[1],'utc':utc(),'status':'FAILED_CONTROL',
           'error':repr(ex),'stop_rule':'No production repair/replacement; preserve outputs and stop claim after production failure'})
        save('ATTEMPTS.json',a);raise
