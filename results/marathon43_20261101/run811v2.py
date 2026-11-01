import sys; print('811_CHILD_ENTRY',flush=True); import faulthandler; faulthandler.enable()
import copy, datetime, hashlib, json, resource, signal, time
from pathlib import Path
signal.alarm(0);signal.setitimer(signal.ITIMER_REAL,0)
import observer811 as A
import checker811 as B
import report811 as R
D=Path(__file__).resolve().parent

def write(path,x):path.write_text(R.dumps(x))
def checkpoint(stage,**kw):
    row=dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),**kw)
    with (D/'CHECKPOINTS.jsonl').open('a') as f:f.write(R.dumps(row))
def check_seal():
    seal=json.loads((D/'FREEZE.json').read_text())
    for p in seal['files']:
        b=(D/p['path']).read_bytes()
        assert len(b)==p['bytes'] and hashlib.sha256(b).hexdigest()==p['sha256'],p['path']
    amendment=json.loads((D/'CONTROLS_REVISION.json').read_text())
    for pin in amendment['files']:
        b=(D/pin['path']).read_bytes()
        assert len(b)==pin['bytes'] and hashlib.sha256(b).hexdigest()==pin['sha256'],pin['path']
def pipeline(cases,expected,out,flags=None):
    out.mkdir(parents=True,exist_ok=False)
    write(out/'CATALOG.json',cases)
    loaded=json.loads((out/'CATALOG.json').read_text())
    decision=R.decide(loaded,expected,flags)
    write(out/'DECISION.json',decision)
    md=R.render(json.loads((out/'DECISION.json').read_text()))
    (out/'REPORT.md').write_text(md)
    errors=R.separate_validate(loaded,expected,json.loads((out/'DECISION.json').read_text()),(out/'REPORT.md').read_text())
    return decision,errors

def preflight():
    expected=[s for s in A.specifications() if s['id'] in ('S1-22-0-RL','S1-22-0-PC','S2-0-P','S2-0-ER')]
    cases=[A.make(s) for s in expected]
    base=D/'generated/preflight2'
    decision,e=pipeline(cases,expected,base/'valid');assert not e,e
    controls=[]
    def faulty(name,case_index,mutator,predicate):
        cc=copy.deepcopy(cases);mutator(cc[case_index]);assert predicate(cc[case_index]),name+':isolation_not_applicable'
        dec,errs=pipeline(cc,expected,base/name)
        assert errs,name+':undetected'
        controls.append(dict(name=name,applicable=True,legal_companion='valid',detected=True,errors=errs))
    def replace_fault(c,kind):
        s=next(s for s in expected if s['id']==c['id']);n=A.make(s,kind);c.clear();c.update(n)
    faulty('output_update_order',0,lambda c:replace_fault(c,'order'),lambda c:c['table']!=cases[0]['table'] and all(c['table'][i][a][1]==cases[0]['table'][i][a][1] for i in range(5) for a in range(2)))
    faulty('wrong_composition',2,lambda c:replace_fault(c,'composition'),lambda c:all(c['table'][i][a][0]==cases[2]['table'][i][a][0] for i in range(6) for a in range(3)) and c['table']!=cases[2]['table'])
    def reset_fault(c):
        start=c['packets'][0]['trace']['states'][-1]
        t=A.trace(c['table'],start,c['packets'][1]['source']);t['decoded']=A.decode(c,t['outputs']);c['packets'][1]['trace']=t
    faulty('failed_body_reset',0,reset_fault,lambda c:c['packets'][1]['trace']['start']!=0)
    faulty('adjacent_double',0,lambda c:replace_fault(c,'double'),lambda c:any(any(x==y for x,y in zip(t['outputs'],t['outputs'][1:])) for t in c['traces']))
    def inverse_fault(c):
        for t in c['traces']:t['decoded']=[1-a for a in t['decoded']]
    faulty('failed_inversion',0,inverse_fault,lambda c:any(t['decoded']!=t['word'] for t in c['traces']))
    faulty('block_boundary',0,lambda c:c['packets'][0].update(block=[5,9]),lambda c:c['packets'][0]['trace']==cases[0]['packets'][0]['trace'] and c['packets'][0]['block']!=[4,8])
    faulty('null_leakage',1,lambda c:c.update(table=copy.deepcopy(cases[0]['table'])),lambda c:c['model']=='PC' and c['table']!=cases[1]['table'])
    def block_fault(c):c['packets'][0]['trace']['outputs'][4]=c['packets'][0]['trace']['outputs'][5]
    faulty('protected_trace_corruption',0,block_fault,lambda c:c['packets'][0]['block']==[4,8] and c['packets'][0]['trace']['outputs'][4]==c['packets'][0]['trace']['outputs'][5])
    faulty('residual_partition',0,lambda c:c.update(partition=[0]*5),lambda c:c['table']==cases[0]['table'] and c['partition']!=cases[0]['partition'])
    faulty('merger_certificate',0,lambda c:c['mergers'].append([0,0,0,0,0]),lambda c:c['table']==cases[0]['table'] and c['mergers'][-1][0]==c['mergers'][-1][1])
    faulty('source_mismatch',2,lambda c:c['packets'][0].update(source=[2]+c['packets'][0]['source'][1:]),lambda c:c['packets'][0]['trace']==cases[2]['packets'][0]['trace'] and c['packets'][0]['source']!=cases[2]['packets'][0]['source'])
    # Administrative branches all pass through serialized real data and the
    # final renderer/parser. Missing is never represented as a zero result.
    branches=[]
    for name,flags,want in [('cap',{'cap':True},'INCOMPLETE'),('missing',{'missing':True},'INCOMPLETE'),('null_not_ready',{'null_ready':False},'NULL_NOT_READY'),('instrument_weak',{'instrument_ready':False},'INSTRUMENT_WEAK'),('failed_control',{'failed_control':True},'FAILED_CONTROL')]:
        dec,errs=pipeline(cases,expected,base/name,flags);assert not errs,errs;assert dec['status']==want
        branches.append(dict(name=name,status=dec['status'],validated=True))
    cc=cases[:-1];dec,errs=pipeline(cc,expected,base/'count_missing');assert dec['status']=='INCOMPLETE' and any('count_or_missing' in e for e in errs)
    controls.append(dict(name='count_missing',applicable=True,legal_companion='valid',detected=True,errors=errs))
    # Actual finalizer/report faults with unchanged constructed encoders.
    for name in ('decision_count','decision_label','renderer_count','parser_label','cap_as_exact'):
        dec=copy.deepcopy(decision);md=R.render(dec)
        if name=='decision_count':dec['trace_count']-=1;md=R.render(dec)
        if name=='decision_label':dec['status']='INCOMPLETE';md=R.render(dec)
        if name=='renderer_count':md=md.replace('Traces: '+str(dec['trace_count']),'Traces: 0')
        if name=='parser_label':md=md.replace('Status: CONSTRUCTIVE_SCREEN_COMPLETE','Status: INCOMPLETE')
        if name=='cap_as_exact':dec['flags']={'cap':True};md=R.render(dec)
        folder=base/name;folder.mkdir();write(folder/'DECISION.json',dec);(folder/'REPORT.md').write_text(md)
        errs=R.separate_validate(json.loads((base/'valid/CATALOG.json').read_text()),expected,json.loads((folder/'DECISION.json').read_text()),(folder/'REPORT.md').read_text());assert errs,name
        controls.append(dict(name=name,applicable=True,legal_companion='valid',detected=True,errors=errs))
    # Explicit complete transducer/metadata/count/report comparison pre-pilot.
    assert A.specifications()==B.specifications()
    for c,s in zip(cases,expected):assert c==B.make(s),c['id']
    for c in controls:
        c['isolated']=c['name']!='null_leakage'
        if c['name']=='null_leakage':c['qualification']='Table substitution changes dimension as well as model semantics; detected compound integrity control only, no isolated causal-null sensitivity credit.'
    result=dict(status='PASS',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),fixtures=len(cases),detected_faults=len(controls),applicable_isolated_faults=sum(c['isolated'] for c in controls),faults=controls,branches=branches,valid_status=decision['status'],real_pipeline=True,required_late_controls=0,all_fixed_controls_before_pilot=True,preflight_repair='Initial source-mutant changed aliased trace.word and source together. Replaced only metadata list; original code, freeze and failed attempt preserved. Before pilot; science law/domain/decision unchanged.')
    write(D/'PREFLIGHT.json',result)
    return result

def study(mode):
    before=time.process_time();out=D/'generated'/mode
    expected=A.specifications() if mode!='rebuild' else B.specifications()
    cases=A.catalog() if mode!='rebuild' else B.catalog()
    decision,errs=pipeline(cases,expected,out)
    assert not errs,errs
    assert decision['status']=='CONSTRUCTIVE_SCREEN_COMPLETE',decision
    assert decision['case_count']==30 and decision['trace_count']==22365 and decision['pair_count']==1161 and decision['packet_count']==96
    compared=[]
    if mode in ('main','rebuild'):
        prior=D/'generated'/('pilot' if mode=='main' else 'main')
        for name in ('CATALOG.json','DECISION.json','REPORT.md'):
            x=(out/name).read_bytes();y=(prior/name).read_bytes();assert x==y,name
            compared.append(dict(file=name,bytes=len(x),sha256=hashlib.sha256(x).hexdigest(),equal=True))
    r=dict(mode=mode,status=decision['status'],utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),process_cpu_seconds=time.process_time()-before,case_count=decision['case_count'],trace_count=decision['trace_count'],pair_count=decision['pair_count'],packet_count=decision['packet_count'],rows=decision['rows'],comparison=compared,empty_storage_at_entry=True,independent_observer=(mode=='rebuild'),complete_objects=True)
    write(D/(mode.upper()+'.json'),r)
    return r

if __name__=='__main__':
    mode=sys.argv[1];check_seal();checkpoint('before_'+mode)
    r=preflight() if mode=='preflight' else study(mode)
    checkpoint('after_'+mode,status=r['status']);print(R.dumps({k:v for k,v in r.items() if k not in ('faults','rows')}),flush=True)
