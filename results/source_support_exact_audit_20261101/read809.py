"""Audited syntax-only selection. No historical module is imported or executed.

This is a read discipline, not filesystem/OS isolation. Authorization of the
ENTIRE request precedes open/read; parse failures return no source. Literal
constants may be returned only when loaded by a selected function, recursively
through other literal constants. No name catalogue is returned.
"""
import ast
import hashlib
import json
from pathlib import Path
from datetime import datetime, timezone

D = Path(__file__).resolve().parent
H = D.parent / 'delayed_rung_reissue_20261101'
PRE = {'source_model795.py': ('params','lcp','tree','source')}
POST = {**PRE, 'source_probability.py': ('probability',),
        'source_bounds.py': ('openings',), 'encoder_template795.py': ('source',)}
META = ('INPUT_PINS.json','RELOCATION.json')
LOG = D / 'ACCESS.jsonl'

def event(**x):
    x['utc'] = datetime.now(timezone.utc).isoformat()
    with LOG.open('a') as f: f.write(json.dumps(x, sort_keys=True)+'\n')

def sealed():
    p = D/'INDEPENDENT_SEAL.json'
    if not p.exists(): return False
    s = json.loads(p.read_text())
    if not s.get('phase_post_authorized',False): return False
    return all(hashlib.sha256((D/k).read_bytes()).hexdigest()==v for k,v in s['sha256'].items())

def authorize(requests, phase, policy=None):
    allowed = (PRE if phase=='pre' else POST) if policy is None else policy
    if phase not in ('pre','post'): raise PermissionError('invalid phase')
    # Reject the whole mixed request before the caller reads even its first file.
    for path, names in requests:
        if path not in allowed or not names or len(set(names))!=len(names):
            raise PermissionError('unlisted path/empty/duplicate request')
        if any(n not in allowed[path] for n in names):
            raise PermissionError('unlisted function')

def extract(requests, phase='pre', _test_root=None, _test_policy=None):
    try:
        authorize(requests,phase,_test_policy)
        if phase=='post' and _test_root is None and not sealed():
            raise PermissionError('independent seal missing/changed')
    except PermissionError as e:
        event(kind='denial',phase=phase,requests=requests,reason=str(e),opened=False)
        raise
    root = H if _test_root is None else _test_root
    results=[]
    for path,names in requests:
        b=(root/path).read_bytes()
        module=ast.parse(b,filename=path)
        selected=[n for n in module.body if isinstance(n,ast.FunctionDef) and n.name in names]
        if len(selected)!=len(names): raise ValueError('missing/duplicate selected definition')
        if any(n.decorator_list for n in selected): raise ValueError('decorated definition')
        literals={}
        nonliteral_assignments=set()
        for node in module.body:
            if isinstance(node,ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Name):
                try: ast.literal_eval(node.value)
                except (ValueError,TypeError):
                    nonliteral_assignments.add(node.targets[0].id)
                    continue
                literals[node.targets[0].id]=node
            if isinstance(node,ast.AnnAssign) and isinstance(node.target,ast.Name):
                try: ast.literal_eval(node.value)
                except (ValueError,TypeError):
                    nonliteral_assignments.add(node.target.id)
                    continue
                literals[node.target.id]=ast.Assign(targets=[node.target],value=node.value)
        used={n.id for f in selected for n in ast.walk(f) if isinstance(n,ast.Name) and isinstance(n.ctx,ast.Load)}
        needed=[]
        for name,node in literals.items():
            if name in used: needed.append(node)
        unavailable=sorted(used & nonliteral_assignments)
        out=ast.Module(body=needed+selected,type_ignores=[])
        result=ast.unparse(out)+'\n'
        event(kind='extract',phase=phase,path=str(root/path),functions=names,
              sha256=hashlib.sha256(b).hexdigest(),size=len(b),
              selected_sha256=hashlib.sha256(result.encode()).hexdigest(),
              literal_constants=[n.targets[0].id for n in needed],
              required_nonliteral_constants=unavailable)
        results.append(result)
    return results

def metadata(name):
    if name not in META:
        event(kind='denial',phase='metadata',requests=[name],opened=False)
        raise PermissionError(name)
    b=(H/name).read_bytes()
    event(kind='metadata',path=str(H/name),sha256=hashlib.sha256(b).hexdigest(),size=len(b))
    return json.loads(b)

def authenticate(path, expected):
    if path not in POST: raise PermissionError(path)
    b=(H/path).read_bytes()
    digest=hashlib.sha256(b).hexdigest()
    event(kind='hash_only',path=str(H/path),sha256=digest,size=len(b),expected=expected)
    if digest!=expected: raise ValueError('PIN MISMATCH')
    return {'path':path,'sha256':digest,'size':len(b)}

def selftest():
    t=D/'generated/reader_standins'; t.mkdir(parents=True,exist_ok=True)
    (t/'safe.py').write_text('K=3\ndef good(x): return x+K\ndef forbidden(): return 99\n')
    policy={'safe.py':('good',)}
    denials=0
    for phase in ('pre','post'):
        for req in ([('safe.py',('forbidden',))], [('absent.py',('good',))],
                    [('safe.py',('good',)),('safe.py',('forbidden',))],
                    [('../safe.py',('good',))], [('safe.py',('*',))]):
            try: extract(req,phase,t,policy)
            except PermissionError: denials+=1
            else: raise AssertionError('denial failure')
    a=extract([('safe.py',('good',))],'pre',t,policy)[0]
    assert 'forbidden' not in a and 'K = 3' in a
    return {'denials_before_open':denials,'selected_only':True,'phases':['pre','post']}

if __name__=='__main__':
    print(json.dumps(selftest(),sort_keys=True))
