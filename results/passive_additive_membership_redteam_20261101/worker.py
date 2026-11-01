"""Single serial scientific child. Invoked only through unchanged boot754."""
import os,sys,signal,faulthandler,resource,json,traceback
from pathlib import Path
from datetime import datetime,timezone
for which in (signal.ITIMER_REAL,signal.ITIMER_VIRTUAL,signal.ITIMER_PROF):signal.setitimer(which,0)
faulthandler.enable()
print('ENTRY857',flush=True)
D=Path(__file__).resolve().parent
def put(name,obj):
    from codec import dump
    (D/(name+'.json')).write_bytes(dump(obj))
def full(stage):
    import pipeline
    if stage in ['coldB','mainB']:import engine_b as engine
    else:import engine_a as engine
    mode=stage if stage in ['suppress','global12'] else 'normal'
    r=pipeline.production(engine,D/'generated'/stage,mode=mode)
    s=r['summary'];c=r['consumer']
    assert (s['rows'],s['events'],s['epsilon'],s['kernel_states'],s['kernel_cells'],s['positive'],s['zero'])==(624,1392,36,2052,165636,56952,108684)
    assert c['expected_rows_visited']==624 and c['kernel_probability_cells_visited']==165636 and c['kernel_owner_cells_visited']==165636
    assert c['scalar_checks']<=450000 and r['seals']['report']['bytes']<=8000000
    if mode=='normal':
        assert c['accepted'] and all(s[x]==0 for x in ['rule_fail','source_fail','replay_fail','weight_fail','doubles'])
        assert sum(x['kernel_equal'] for x in r['decision'])==12
        assert sum(not x['kernel_equal'] for x in r['decision'])==6
        assert all(x['support_equal'] and not x['fixed_source_equal'] and x['reset_singletons_equal'] for x in r['decision'])
        from codec import parse
        report=parse((D/'generated'/stage/'report.json').read_bytes())
        witnesses=[]
        for dec in report['decisions']:
            if '.distinct' not in dec['id']:continue
            atom=next(x for m in report['mass'] if m['id']==dec['id'] for x in m['atoms'] if x[0]==dec['witness_wires'][0])
            assert atom[1]!=atom[2];witnesses.append(dict(id=dec['id'],wire=atom[0],ADD=atom[1],SWAP=atom[2]))
        assert len(witnesses)==6;r['distinct_witnesses']=witnesses
    else:
        assert not c['accepted'] and c['syntax_ok']
        assert s['rule_fail']>0 and s['source_fail']>0 and s['replay_fail']>0 and s['weight_fail']>0
        assert c['kernel_probability_mismatches']>0 and c['kernel_owner_mismatches']>0
        assert c['bad_rows']>0 and c['unchanged_rows']>=36 and r['epsilon_retained']==36
        assert c['errors'].get('mass',0)>0 and c['errors'].get('rows',0)>0
        # Surviving uniform/tied equality is expected even for an incorrect rule.
        assert all(x['kernel_equal'] for x in r['decision'] if '.distinct' not in x['id'])
    return r
def main():
    stage=sys.argv[1]
    if stage=='interrupt':signal.pause();return
    cap=180 if stage in ['contract','controls'] else 20
    resource.setrlimit(resource.RLIMIT_CPU,(cap,cap+1))
    if stage=='contract':
        import contract;r=contract.check()
    elif stage=='controls':
        import pipeline;r=pipeline.controls(D/'generated'/'controls')
    else:r=full(stage)
    r['completed_utc']=datetime.now(timezone.utc).isoformat();put(stage,r)
    print(json.dumps(dict(stage=stage,status='PASS',receipt=str(D/(stage+'.json')))),flush=True)
if __name__=='__main__':
    try:main()
    except BaseException as exc:
        put('FAILED_'+sys.argv[1],dict(status='FAILED',exception=type(exc).__name__,message=str(exc),traceback=traceback.format_exc(),stage=sys.argv[1]))
        raise
