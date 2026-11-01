"""Single-purpose audited AST selector; never executes historical code."""
import ast, hashlib, json
from pathlib import Path
from datetime import datetime, timezone
D=Path(__file__).resolve().parent
H=D.parent/'delayed_rung_reissue_20261101'
ALLOWED=('source','tree','lcp')

def select(names, path='source_model795.py'):
    event={'utc':datetime.now(timezone.utc).isoformat(),'names':names,'path':path}
    if path!='source_model795.py' or not names or len(set(names))!=len(names) or any(n not in ALLOWED for n in names):
        event.update(opened=False,decision='DENIED')
        with (D/'ACCESS.jsonl').open('a') as f:f.write(json.dumps(event)+'\n')
        raise PermissionError('outside explicit function boundary')
    pins=json.loads((D.parent/'source_support_exact_audit_20261101/PIN_METADATA_INPUT_PINS.json').read_text())
    relocation=json.loads((D.parent/'source_support_exact_audit_20261101/PIN_METADATA_RELOCATION.json').read_text())
    pin=next(x for x in relocation if x['destination']==path)
    original=next(x for x in pins if x['path']==pin['source'])
    b=(H/path).read_bytes(); digest=hashlib.sha256(b).hexdigest()
    assert digest==pin['copy_sha256']==original['sha256'] and len(b)==original['bytes']
    module=ast.parse(b)
    fs=[x for x in module.body if isinstance(x,ast.FunctionDef) and x.name in names]
    assert len(fs)==len(names) and all(not f.decorator_list for f in fs)
    used={x.id for f in fs for x in ast.walk(f) if isinstance(x,ast.Name) and isinstance(x.ctx,ast.Load)}
    local={x.id for f in fs for x in ast.walk(f) if isinstance(x,ast.Name) and isinstance(x.ctx,ast.Store)}
    local|={x.arg for f in fs for x in ast.walk(f) if isinstance(x,ast.arg)}
    literal=[]
    # Inspect values only of assignments actually loaded by selected functions.
    # Nonliteral dependencies are reported by NAME only, never expression/value.
    unresolved=[]
    for n in sorted(used-local-set(names)):
        nodes=[x for x in module.body if isinstance(x,ast.Assign) and len(x.targets)==1 and isinstance(x.targets[0],ast.Name) and x.targets[0].id==n]
        if len(nodes)==1:
            try:ast.literal_eval(nodes[0].value)
            except (ValueError,TypeError):unresolved.append(n)
            else:literal.append(nodes[0])
        else:unresolved.append(n)
    selected=ast.unparse(ast.Module(body=literal+fs,type_ignores=[]))+'\n'
    event.update(opened=True,decision='SELECTED',sha256=digest,bytes=len(b),
                 literal_constants=[x.targets[0].id for x in literal],free_dependency_names=unresolved,
                 selection_sha256=hashlib.sha256(selected.encode()).hexdigest())
    with (D/'ACCESS.jsonl').open('a') as f:f.write(json.dumps(event,sort_keys=True)+'\n')
    return selected,event

if __name__=='__main__':
    import signal,faulthandler
    signal.alarm(0);faulthandler.enable();print('ENTRY812 reader',flush=True)
    denials=0
    for args in [(('params',),), (('ORIGINAL_FORKS',),), (('source','params'),), (('source',),'../source_model795.py'), (('*',),)]:
        try:select(*args)
        except PermissionError:denials+=1
        else:raise AssertionError('boundary failure')
    s,e=select(ALLOWED)
    (D/'SELECTED_GENERATOR.txt').write_text(s)
    (D/'READ_RECEIPT.json').write_text(json.dumps({'denials_before_open':denials,'selection':e},indent=2)+'\n')
    print(s)
