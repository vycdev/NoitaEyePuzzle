"""Production report route and frozen small controls, with full semantic C."""
from pathlib import Path
import json,hashlib,copy
from fractions import Fraction
from codec import dump,parse
import consumer_c

def production(engine,outdir,small=False,only=None,mode='normal',cap=None,fault=None):
    # Physical/inverse/replay/observer, then exact kernels/mass and decisions.
    report=engine.make(small,only,mode,cap)
    if fault=='inverse':report['rows'][-1]['inverse']=[2,2]
    elif fault=='weight':report['rows'][-1]['mass']='1/999'
    elif fault=='normalization':
        h=next(x for x in report['hist'] if x['length']==2 and x['total']!='1');h['total']='1'
    elif fault=='zero':
        row=report['kernels'][0]['rows'][0];row['p'].pop(next(i for i,p in enumerate(row['p']) if p=='0'))
    elif fault=='row':report['rows'].pop(-1)
    elif fault=='epsilon':report['rows']=[r for r in report['rows'] if r['source']]
    elif fault=='summary':report['summary']['events']+=1
    elif fault=='verdict':report['decisions'][0]['verdict']='CERTIFIED_ADDITIVE'
    elif fault=='false_complete':report['status']='COMPLETE'
    elif fault=='calibration':
        for d in report['decisions']:d['fixed_source_equal']=d['reset_singletons_equal']
    elif fault=='law_function':
        for d in report['decisions']:d['fixed_source_equal']=d['kernel_equal']
    elif fault=='empty_report':report={}
    elif fault=='naming':
        r=next(r for r in report['rows'] if '.cube.' in r['id'] and r['source']);r['wire']=r['coordinates'][1:]
    body=dump(report)
    if fault=='malformed':body=body[:-3]
    elif fault=='trailing':body+=b' TRAILING'
    outdir.mkdir(parents=True,exist_ok=False)
    # Original FULL report is sealed before parser or C. Every downstream byte
    # stream has a separate committed-size/hash receipt, not just a summary.
    (outdir/'report.json').write_bytes(body)
    report_seal=dict(bytes=len(body),sha256=hashlib.sha256(body).hexdigest())
    parsed={};syntax=True;parse_error=None
    try:parsed=parse(body)
    except (ValueError,UnicodeError) as exc:syntax=False;parse_error=type(exc).__name__
    c=consumer_c.consume(parsed,small,only,cap,syntax)
    streams={}
    if syntax and isinstance(parsed,dict):
        streams['physical']=[{k:r[k] for k in ['id','source','coordinates','wire']} for r in parsed.get('rows',[]) if isinstance(r,dict)]
        streams['inverse']=[{k:r[k] for k in ['id','inverse','inverse_coordinates','replay','source_replay','mass']} for r in parsed.get('rows',[]) if isinstance(r,dict)]
        streams['observer']=[r['observer'] for r in parsed.get('rows',[]) if isinstance(r,dict)]
        streams['law']={k:parsed.get(k) for k in ['kernels','hist','mass']}
        streams['decision']=parsed.get('decisions')
        streams['parsed']=parsed
    streams['consumer']=c
    seals={'report':report_seal}
    for name,obj in streams.items():
        raw=dump(obj);(outdir/(name+'.json')).write_bytes(raw);seals[name]=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
    info=dict(seals=seals,consumer=c,parse_error=parse_error,entire_input_bytes=len(body),summary=report.get('summary') if isinstance(report,dict) else None,decision=report.get('decisions') if isinstance(report,dict) else None)
    if 'rows' in report:
        info['full_rows']=len(report['rows']);info['epsilon_retained']=sum(not r['source'] for r in report['rows'])
    return info

def controls(outdir):
    import engine_a
    lawful=[('base',None,None),('epsilon','epsilon',None),('unchanged','unchanged',None),('named','named',None),('uniform','uniform',None),('tied','tied',None),('cap0',None,0),('empty','empty',None)]
    faults=['suppress','global12','reset1','inverse','weight','normalization','zero','row','epsilon','summary','verdict','false_complete','calibration','law_function','malformed','trailing','empty_report','naming']
    rows=[]
    for name,only,cap in lawful:
        r=production(engine_a,outdir/('legal_'+name),True,only,'normal',cap)
        rows.append(dict(name=name,lawful=True,passed=r['consumer']['accepted'],consumer=r['consumer'],summary=r['summary'],seals=r['seals']))
    for name in faults:
        physical=name in ['suppress','global12','reset1'];cap=0 if name=='false_complete' else None
        r=production(engine_a,outdir/('fault_'+name),True,None,name if physical else 'normal',cap,None if physical else name)
        rows.append(dict(name=name,lawful=False,physical=physical,passed=not r['consumer']['accepted'],consumer=r['consumer'],summary=r['summary'],seals=r['seals']))
    assert all(r['passed'] for r in rows),'REQUIRED_CONTROL_FAILURE'
    return dict(status='PASS',lawful=8,faults=18,semantic_routes=sum(x['consumer']['syntax_ok'] for x in rows),parser_only=sum(not x['consumer']['syntax_ok'] for x in rows),routes=rows)

def compare(left,right):
    names=['physical','inverse','observer','law','decision','report','parsed','consumer'];rows=[]
    for name in names:
        a=(left/(name+'.json')).read_bytes();b=(right/(name+'.json')).read_bytes()
        # Entire parser and equality of entire semantic objects accompany bytes.
        oa=parse(a);ob=parse(b);rows.append(dict(stream=name,bytes=len(a),byte_equal=a==b,semantic_equal=oa==ob,sha256=hashlib.sha256(a).hexdigest()))
    assert all(r['byte_equal'] and r['semantic_equal'] for r in rows),'FULL_STREAM_COMPARISON_FAILURE'
    return dict(status='PASS',streams=rows,total_bytes=sum(r['bytes'] for r in rows))
