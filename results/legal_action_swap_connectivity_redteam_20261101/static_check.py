"""Independent source/plan checker; imports no scientific implementation."""
import ast,json,copy,math,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent
def literal(file,name):
    tree=ast.parse((D/file).read_text())
    for x in tree.body:
        if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in x.targets):return ast.literal_eval(x.value)
    raise AssertionError(name)
def plan():
    return {'six_actual':6,'additional_unused':8,'spent_before_main':4,'remaining':2,'remaining_factor':2,
      'fixed_control_slots':48,'fixed_denominator':64,'producer_prepares':1,'C_prepares':1,
      'report_parser_passes':2,'parsed_parser_passes':1,'production_parser_passes':1,
      'bindings':['prepare:list','graphs:list','paths:list','physical:list','inverses:list','observers:list','consume:dict'],
      'finally_meter':True,'boundary_C':{'zero_size':1,'A_equals_N':1,'N1':1,'singleton':1,'cap0':1,'epsilon':1}}
def check(p,source=True):
    unit=literal('core.py','UNIT');ceil=literal('core.py','CEIL');admin=literal('core.py','ADMIN')
    assert p['six_actual']==6 and p['additional_unused']==8
    assert p['fixed_control_slots']>=36 and p['fixed_denominator']==64
    assert p['producer_prepares']==p['C_prepares']==1
    assert p['production_parser_passes']==1 and p['report_parser_passes']==2 and p['parsed_parser_passes']==1
    assert p['bindings']==plan()['bindings'] and p['finally_meter'] and p['boundary_C']==plan()['boundary_C']
    equivalent=p['spent_before_main']+p['remaining_factor']*p['remaining']+p['additional_unused']
    assert equivalent==16 and p['remaining_factor']==2
    totals=[0]*5;initial=[0]*5;components={}
    for k,v in unit.items():
        fixed=[p['fixed_control_slots']*(math.ceil(x/p['fixed_denominator']) if j<4 else x/p['fixed_denominator']) for j,x in enumerate(v)]
        components[k]={'unit':v,'fixed':fixed,'before_main':[equivalent*x+y for x,y in zip(v,fixed)]}
        for j in range(5):
            totals[j]+=equivalent*v[j]+fixed[j]
            initial[j]+=(p['six_actual']+p['additional_unused'])*v[j]+fixed[j]
    totals=[a+b for a,b in zip(totals,admin)];initial=[a+b for a,b in zip(initial,admin)]
    assert all(a<=b for a,b in zip(totals,ceil)),(totals,ceil)
    assert all(a<=b for a,b in zip(initial,ceil))
    if source:
        for file in ['route_a.py','route_b.py']:
            t=ast.parse((D/file).read_text());funcs={x.name:x for x in t.body if isinstance(x,ast.FunctionDef)}
            for name in ['prepare','graphs','paths','physical','inverses','observers']:
                assert name in funcs and any(isinstance(x,ast.Return) for x in ast.walk(funcs[name]))
            assert not any(isinstance(x,(ast.Import,ast.ImportFrom)) and 'route_' in ast.unparse(x) for x in ast.walk(t))
        core=ast.parse((D/'core.py').read_text());pipe=next(x for x in core.body if isinstance(x,ast.FunctionDef) and x.name=='pipeline')
        calls=[x for x in ast.walk(pipe) if isinstance(x,ast.Call)]
        for name in ['prepare','graphs','paths','physical','inverses','observers']:
            assert sum(isinstance(x.func,ast.Attribute) and x.func.attr==name for x in calls)==1
        assert sum(isinstance(x.func,ast.Name) and x.func.id=='consume' for x in calls)==1
        assert sum(isinstance(x.func,ast.Name) and x.func.id=='strict' for x in calls)==1
        assert any(isinstance(x,ast.Try) and x.finalbody and 'meter.save()' in ast.unparse(x.finalbody[0]) for x in ast.walk(pipe))
        worker=(D/'worker.py').read_text();ct=ast.parse(worker)
        controls=next(x for x in ct.body if isinstance(x,ast.FunctionDef) and x.name=='controls')
        assert 'for name in ROSTER' in ast.unparse(controls) and 'pipeline(' in ast.unparse(controls)
        assert "'promised_C'" in ast.unparse(controls) and 'finally' in ast.unparse(controls)
        compare=next(x for x in ct.body if isinstance(x,ast.FunctionDef) and x.name=='compare')
        assert sum(isinstance(x,ast.Call) and isinstance(x.func,ast.Name) and x.func.id=='strict' for x in ast.walk(compare))==2
        assert 'prepare(' not in ast.unparse(compare) and 'consume(' not in ast.unparse(compare)
        c=(D/'third.py').read_text();assert "branch='INCOMPLETE_CAP0'" in c and 'EMPTY_DOMAIN' in c and 'EMPTY_LEGAL_GRAPH' in c
        assert "assert same(report['witness'],cw)" in c
        assert 'from third import consume' in (D/'core.py').read_text()
    return {'initial':initial,'before_main':totals,'ceilings':ceil,'components':components,'fixed_delivery':admin}
def main():
    p=plan();bounds=check(p);rejected=[]
    changes=[('third_report_parser',{'report_parser_passes':3}),('repeated_prepare',{'producer_prepares':2}),
      ('missing_reserves',{'additional_unused':0}),('undefined_binding',{'bindings':[]}),
      ('missing_finally',{'finally_meter':False}),('boundary_bypass',{'boundary_C':{}}),
      ('undefined_return_shape',{'bindings':['prepare:unknown']})]
    for name,change in changes:
        q=copy.deepcopy(p);q.update(change)
        try:check(q,False)
        except AssertionError:rejected.append(name)
        else:raise AssertionError('checker failed to reject '+name)
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in D.glob('*.py')}
    out={'status':'PASS','plan':p,'bounds':bounds,'rejected_adversaries':rejected,'source_sha256':hashes}
    (D/'STATIC_CHECK.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
    print('STATIC PASS',bounds['before_main'])
if __name__=='__main__':main()
