"""Actual locator -> certificate -> JSON/finalizer/table/parser -> independent check."""
from pathlib import Path
from common804 import *
from verifier804 import build,decision,Reject
from reference804 import validate

def consume(input_path,pin,certificate_path,state=None):
    cert=read(certificate_path)
    try:
        if digest(input_path)!=pin:raise Reject('locator authentication')
        case=read(input_path)
        result=decision(case,cert,state)
    except (ValueError,KeyError,TypeError,IndexError):
        st=passing() if state is None else dict(state);st['controls']=False
        result=dict(label=finalizer(st),state=st)
    row=dict(id=cert['id'],label=result['label'],**cert['metrics'])
    envelope=dict(decision=result,row=row,certificate_sha256=digest(certificate_path)['sha256'])
    output=certificate_path.with_suffix('.decision.json');save(output,envelope)
    serialized=read(output)
    table=render([serialized['row']]);output.with_suffix('.md').write_text(table)
    parsed=parse(output.with_suffix('.md').read_text())
    assert parsed==[serialized['row']]
    assert parsed[0]['label']==finalizer(serialized['decision']['state'])
    if result['label']!='FAILED_CONTROL' and cert['mode']=='FULL':
        independent=validate(case,cert)
        assert all(parsed[0][k]==cert['metrics'][k] for k in ('R','J','M','largest'))
    else:independent=None
    return dict(envelope=serialized,reference_operations=independent)

def run_case(case,L,s,identity,out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    inp=out/(identity+'.input.json');path=out/(identity+'.certificate.json')
    save(inp,case);pin=digest(inp)
    cert=build(read(inp),L,s,identity);save(path,cert)
    result=consume(inp,pin,path)
    return cert,result,inp,pin,path
