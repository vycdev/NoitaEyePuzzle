"""Authenticated serialized route through final reporting and a separate oracle."""
from common807 import *
from index807 import build,decision
from reference807 import validate
def consume(inp,pin,path,state=None,independent=True):
    cert=read(path)
    try:
        assert digest(inp)==pin,'locator pin'
        case=read(inp);result=decision(case,cert,state)
    except (ValueError,KeyError,TypeError,IndexError,AssertionError):
        st=passing() if state is None else dict(state);st['controls']=False
        result=dict(label=finalizer(st),state=st)
    row=dict(id=cert['id'],label=result['label'],**cert['metrics'])
    envelope=dict(decision=result,row=row,certificate_sha256=digest(path)['sha256'])
    target=path.with_suffix('.decision.json');save(target,envelope)
    got=read(target);table=render([got['row']]);target.with_suffix('.md').write_text(table)
    parsed=parse(target.with_suffix('.md').read_text());assert parsed==[got['row']]
    assert parsed[0]['label']==finalizer(got['decision']['state'])
    if independent and result['label']!='FAILED_CONTROL':validate(case,cert)
    return got
def run_case(case,L,s,identity,out,independent=True):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    inp=out/(identity+'.input.json');path=out/(identity+'.certificate.json')
    save(inp,case);pin=digest(inp);cert=build(read(inp),L,s,identity);save(path,cert)
    got=consume(inp,pin,path,independent=independent)
    return cert,got,inp,pin,path
