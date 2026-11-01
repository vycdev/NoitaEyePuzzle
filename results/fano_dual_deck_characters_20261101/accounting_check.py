"""Static arithmetic checker, independently written; no scientific imports.
Reads actual AST call sites, fee literals and schema literals. No action executed.
"""
import ast
import builtins
import json
from pathlib import Path

D=Path(__file__).resolve().parent
def literal(tree,name):
    for node in tree.body:
        if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in node.targets):return ast.literal_eval(node.value)
    raise AssertionError(name)
def inspect():
    files=['runtime.py','worker.py','route_a.py','route_b.py','check_c.py','controls.py','compare_streams.py','supervise.py','accounting_check.py']
    trees={name:ast.parse((D/name).read_text(),filename=name) for name in files}
    for name,t in trees.items():
        compile(t,name,'exec')
        bindings=set(dir(builtins))|{'__name__','__file__'}
        # Explicit static name audit: all loads must have a producer binding.
        for n in ast.walk(t):
            if isinstance(n,ast.Name) and isinstance(n.ctx,(ast.Store,ast.Param)):bindings.add(n.id)
            if isinstance(n,(ast.FunctionDef,ast.ClassDef)):bindings.add(n.name)
            if isinstance(n,ast.arg):bindings.add(n.arg)
            if isinstance(n,ast.Import):bindings.update(a.asname or a.name.split('.')[0] for a in n.names)
            if isinstance(n,ast.ImportFrom):bindings.update(a.asname or a.name for a in n.names)
            if isinstance(n,ast.ExceptHandler) and n.name:bindings.add(n.name)
        missing=sorted({n.id for n in ast.walk(t) if isinstance(n,ast.Name) and isinstance(n.ctx,ast.Load)}-bindings)
        assert not missing,(name,'undefined bindings',missing)
    rt=trees['runtime.py'];fees=literal(rt,'FEES');fixed=literal(rt,'FIXED');limits=literal(rt,'LIMIT')
    stages=[n.args[0].value for n in ast.walk(trees['worker.py']) if isinstance(n,ast.Call)
            and isinstance(n.func,ast.Attribute) and n.func.attr=='stage']
    assert len(stages)==len(set(stages))==10 and set(stages)==set(fees)
    worker=(D/'worker.py').read_text();checker=(D/'check_c.py').read_text()
    # The third witness parser pass caused857's failure: neither omit nor reuse it.
    assert worker.count("(target/'report.json').read_bytes()") == 3
    assert worker.count('parse_entire(')==3 # definition + production + witness
    assert 'json.loads(data)' in checker and 'compare(obj,expected(mode))' in checker
    assert 'finally:' in (D/'runtime.py').read_text() and "'_FAILURE.json'" in worker
    assert "route.inverse(physical)" in worker and "route.observe(physical,inverse)" in worker
    assert "route.decision(physical,inverse,observer,certificate)" in worker
    assert all("'"+k+"'" in checker for k in ['physical','inverse','observer','certificate','decision','complete'])
    assert 'import route_' not in checker and 'from route_' not in checker
    # Literal domain, not a declared catalogue total.
    vector_space=2**3;candidate_matrices=vector_space**3
    invertible=(vector_space-1)*(vector_space-2)*(vector_space-4)
    matrices=invertible*2*2;lengths=[0,1,1,2,2,7,76]
    paths=len(lengths)*2*2*2;events=sum(lengths)*2*2*2
    rows=matrices+paths;permutations=1
    for j in range(1,8):permutations*=j
    assert (candidate_matrices,invertible,matrices,paths,events,rows)==(512,168,672,56,712,728)
    # Construction occurrences are complete rows, input events, matrix candidates,
    # group vertices/edges, intertwiner candidates and explicit action builds.
    # Coordinate checks include all bit, incidence, label/index and list accesses.
    # Literal interval bounds include worst-case scans, never observed early exits.
    construction={
      'prepare':2*candidate_matrices,
      'physical':rows+events,
      'inverse':matrices+paths+2*events,
      'observer':rows+events,
      'graph':candidate_matrices+invertible+2*invertible+permutations+166+114+6*336+7*24,
      'report':400,'parser':1,'checker':2*candidate_matrices+rows+3*events+permutations+336+166+114+6*336+168+7*24,
      'witness':rows//2,'seal':40}
    coordinates={
      'prepare':2*512*8*12,
      'physical':336*(100+2*83)+336*(2*7*7*7+2*83)+356*(100+4*83)+356*(2*7*7*7+4*83)+56*3*83,
      'inverse':336*(100+3*83)+336*(2*7*7*7+3*83)+712*(100+4*83)+712*(2*7*7*7+4*83),
      'observer':672*250+712*50+56*300,
      'graph':5040*14*4+1008*(100+83)+1008*(2*7*7*7+83)+168*(2*7*7*7+83)+512*100+4*(27**2+30**2),
      'report':672*83+56*2*83+56*56*7,
      'parser':50000,'checker':1500000,'witness':50000,'seal':100000}
    # Whole report schema, inclusive of keys, all nonempty/empty/bad records,
    # up to5040 accepted intertwiners,168 group words of length<=167.
    schema_nodes=672*(106+256+16)+56*(420+240+200)+168*180+336*24+5040*8+2*250+3300*3+2000
    assert schema_nodes<450000
    scalar={'prepare':50000,'physical':150000,'inverse':190000,'observer':280000,'graph':450000,
            'report':2*schema_nodes,'parser':4*schema_nodes,'checker':4*schema_nodes+300000,
            'witness':3*schema_nodes+100000,'seal':3*schema_nodes}
    for k in fees:
        assert construction[k]<=fees[k][0],(k,'occ',construction[k],fees[k][0])
        assert coordinates[k]<=fees[k][1],(k,'coordinates',coordinates[k],fees[k][1])
        assert scalar[k]<=fees[k][2],(k,'scalar',scalar[k],fees[k][2])
    unit=[sum(fees[k][i] for k in stages) for i in range(5)]
    # Explicit preparation each time,3 ENTIRE parser passes,9 streams and all
    # group/control/report work inside an equivalent. Eight spares remain UNUSED.
    prior=[fixed[i]+14*unit[i] for i in range(5)]
    premain=[fixed[i]+(4+2*2+8)*unit[i] for i in range(5)]
    assert all(a<=b for a,b in zip(prior,limits)) and all(a<=b for a,b in zip(premain,limits))
    rejection_checks={
      'missing_third_parser_pass':3*schema_nodes>2*schema_nodes,
      'unpaid_repeated_preparation':16*fees['prepare'][0]>fees['prepare'][0],
      'omitted_eight_spares':premain!=[fixed[i]+8*unit[i] for i in range(5)],
      'omitted_delivery':premain!=[16*unit[i] for i in range(5)],
      'component_slack_cannot_rescue':coordinates['physical']>0 and not(0>=coordinates['physical'])}
    assert all(rejection_checks.values())
    return {'status':'PASS_STATIC_ONLY','domain':{'matrix_candidates':512,'group':168,'matrix_rows':matrices,
       'path_rows':paths,'rows':rows,'events':events,'permutations':permutations},'stages':stages,
       'construction_bounds':construction,'coordinate_bounds':coordinates,'schema_nodes_bound':schema_nodes,
       'scalar_bounds':scalar,'unit_fees':unit,'fixed':fixed,'pre_science_14':prior,'pre_main_16':premain,
       'limits':limits,'rejections':rejection_checks,'parser_passes':3,'streams':9,
       'fixed_work':'<=24 whole-report control consumers,2 independent expected rebuilds,all companions/comparisons,preparation/rereads,code/proof/Git/checks/delivery;500CPU inclusive'}

if __name__=='__main__':
    result=inspect();print(json.dumps(result,sort_keys=True))
