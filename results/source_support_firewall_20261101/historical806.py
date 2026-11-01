"""Postseal, exact-pinned AST definitions only; no historical imports/mains."""
import ast,hashlib,json,types,functools,itertools,math
from fractions import Fraction
from pathlib import Path
import boundary
D=Path(__file__).resolve().parent
H=D.parent/'delayed_rung_reissue_20261101'
ALLOWED={'source_probability.py':['probability'],'source_bounds.py':['openings','parameters','source_entropy'],'encoder_template795.py':['source']}

def selected(filename,names):
    # Reject all names and paths before reading bytes, including a mixed request.
    if filename not in ALLOWED or any(name not in ALLOWED[filename] for name in names):
        boundary.log({'action':'deny_postseal','path':filename,'names':names})
        raise PermissionError('unlisted postseal path/definition')
    assert (D/'INDEPENDENT_SEAL.json').exists()
    rel=json.loads((H/'RELOCATION.json').read_text()); pins=json.loads((H/'INPUT_PINS.json').read_text())
    entry=next(x for x in rel if x['destination']==filename); pin=next(x for x in pins if x['path']==entry['source'])
    data=(H/filename).read_bytes(); digest=hashlib.sha256(data).hexdigest()
    assert digest==entry['copy_sha256']==entry['source_sha256']==pin['sha256'] and len(data)==pin['bytes']
    nodes={node.name:node for node in ast.walk(ast.parse(data)) if isinstance(node,ast.FunctionDef) and node.name in names}
    assert set(nodes)==set(names)
    text='\n\n'.join(ast.get_source_segment(data.decode(),nodes[name]) for name in names)+'\n'
    boundary.log({'action':'allow_postseal','path':str(H/filename),'names':names,'sha256':digest,'extracted_sha256':hashlib.sha256(text.encode()).hexdigest()})
    return text

def load():
    generator=boundary.extract(str(H/'source_model795.py'),['params','lcp','tree','source'])
    g={};exec(compile(generator,'<allowlisted generator>','exec'),g)
    b={};exec(compile(selected('source_bounds.py',['openings']),'<allowlisted openings>','exec'),b)
    ns={'F':Fraction,'old':types.SimpleNamespace(tree=g['tree']),'openings':b['openings'],'functools':functools,'itertools':itertools,'math':math}
    exec(compile(selected('source_probability.py',['probability']),'<allowlisted probability>','exec'),ns)
    c={};exec(compile(selected('encoder_template795.py',['source']),'<allowlisted source constraints>','exec'),c)
    return g,ns['probability'],c['source']

def compiled(p,text,source_function,enabled=True):
    from ortools.sat.python import cp_model
    model=cp_model.CpModel()
    P=[[model.new_int_var(0,p['a']-1,f'p{i}_{t}') for t in range(n)] for i,n in enumerate(p['lengths'])]
    for row,values in zip(P,text):
        for var,x in zip(row,values):model.add(var==x)
    if enabled:source_function(types.SimpleNamespace(model=model,P=P,packet={'params':p}))
    proto=model.Proto()
    solver=cp_model.CpSolver(); solver.parameters.num_search_workers=1; solver.parameters.max_time_in_seconds=10
    status=solver.solve(model)
    answer=True if status in (cp_model.OPTIMAL,cp_model.FEASIBLE) else False if status==cp_model.INFEASIBLE else None
    return {'member':answer,'status':solver.status_name(status),'variables':len(proto.variables),'constraints':len(proto.constraints)}
