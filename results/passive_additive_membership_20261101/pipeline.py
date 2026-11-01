"""Shared schema/report/parser. Independence and shared code explicitly disclosed."""
from pathlib import Path
from spec import dumps,load_entire
from consumer_c import consume

def decision(rows,laws,kernels):
    pairs={}
    for r in rows:
        n,a,m,l,p,w=r['spec']; pairs.setdefault((n,a,m,p,tuple(w)),{})[l]=r['wire']
    return dict(status='COMPLETE',kernel_equal=[[k['key'],k['equal_states']==k['key'][0]] for k in kernels],
                finite_equal=[[l['key'],all(x[1]==x[2] for x in l['cells'])] for l in laws],
                function_equal=all(v.get('ADD')==v.get('SWAP') for v in pairs.values()),
                active_calibration_certifies=False,law_equality_implies_function=False)

def route(engine,ss,destination,mutant='none',fault=None,cap=None):
    folder=Path(destination); folder.mkdir(parents=True,exist_ok=False)
    if cap==0:
        # Actual constructor stops before the first row or kernel, not an edited completion flag.
        rows=[]; tables=[]; laws=[]; kernels=[]; dec={'status':'INCOMPLETE'}; status='INCOMPLETE'
    else:
        rows,tables=engine.build(ss,mutant,cap)
        laws=engine.masses(rows); kernels=engine.kernels(tables,ss)
        dec=decision(rows,laws,kernels); status='COMPLETE'
    physical=dict(rows=rows,tables=tables)
    report=dict(schema='passive-membership-v1',status=status,physical=physical,law=laws,kernel=kernels,decision=dec)
    # Faults alter the real final report. Valid syntax faults still finish independent C.
    if fault=='calibration_membership': dec['active_calibration_certifies']=True
    if fault=='uniform_function':
        dec['law_equality_implies_function']=True; dec['function_equal']=True
    if fault=='wrong_weight': rows[-1]['weight']='1/7'
    if fault=='normalization': laws[-1]['totals'][0]='2/1'
    if fault=='reset': rows[-1]['path'][0]=1
    if fault=='inverse': rows[-1]['inverse']=[0]*len(rows[-1]['inverse'])
    if fault=='zero':
        for law in laws:
            for j,cell in enumerate(law['cells']):
                if cell[1]==cell[2]=='0/1': del law['cells'][j]; break
            else: continue
            break
    if fault=='row': del rows[-1]
    if fault=='epsilon':
        rows[:]=[r for r in rows if r['spec'][5]]
    if fault=='verdict': dec['function_equal']=not dec['function_equal']
    if fault=='report': report['schema']='wrong-schema'
    if fault=='omit_verdict': del report['decision']
    if fault=='false_complete': report['status']='COMPLETE'
    raw=dumps(report)
    if fault=='omit_report': raw=''
    if fault=='truncation': raw=raw[:-5]
    if fault=='trailing': raw+='{}\n'
    streams={'physical.json':dumps(physical),'law.json':dumps({'law':laws,'kernel':kernels}),
             'decision.json':dumps(dec),'report.json':raw}
    try:
        parsed=load_entire(raw)
        verdict=consume(parsed,ss,allow_incomplete=cap==0)
        parsedraw=dumps(parsed)
    except (ValueError,KeyError,TypeError,IndexError) as exc:
        # Retain this as a failure; no semantic sensitivity credit is assigned to exceptions.
        parsedraw=dumps({'parse_or_semantic_exception':type(exc).__name__,'message':str(exc)})
        verdict=dict(accepted=False,complete=False,errors={'INTERFACE_EXCEPTION':1},rows=0)
    streams['parsed.json']=parsedraw; streams['consumer.json']=dumps(verdict)
    for filename,body in streams.items(): (folder/filename).write_text(body)
    return dict(consumer=verdict,bytes=sum(len(x.encode()) for x in streams.values()),
                status=status,rows=len(rows),mutant=mutant,fault=fault)
