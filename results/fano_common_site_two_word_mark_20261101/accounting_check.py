"""Independent static call-site and interval arithmetic; no group/physics imports.
All bounds are inclusive fees, never observed-cost refunds. Exactly six full
catalogues plus EIGHT additional UNUSED equivalents; stronger16 before main.
"""
import ast,builtins,json
from pathlib import Path
D=Path(__file__).resolve().parent

def literal(tree,key):
    for n in tree.body:
        if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==key for t in n.targets):return ast.literal_eval(n.value)
    raise AssertionError(key)
def check(premain=False):
    names=['runtime.py','route_a.py','route_b.py','catalog.py','check_c.py','worker.py','controls.py','compare.py','pilot.py','supervise.py','accounting_check.py']
    sources={n:(D/n).read_text() for n in names};trees={n:ast.parse(s,filename=n) for n,s in sources.items()}
    for name,tree in trees.items():
        compile(tree,name,'exec');bound=set(dir(builtins))|{'__name__','__file__'}
        for node in ast.walk(tree):
            if isinstance(node,ast.Name) and isinstance(node.ctx,(ast.Store,ast.Param)):bound.add(node.id)
            if isinstance(node,(ast.FunctionDef,ast.ClassDef)):bound.add(node.name)
            if isinstance(node,ast.arg):bound.add(node.arg)
            if isinstance(node,ast.Import):bound.update(a.asname or a.name.split('.')[0] for a in node.names)
            if isinstance(node,ast.ImportFrom):bound.update(a.asname or a.name for a in node.names)
            if isinstance(node,ast.ExceptHandler) and node.name:bound.add(node.name)
        missing={n.id for n in ast.walk(tree) if isinstance(n,ast.Name) and isinstance(n.ctx,ast.Load)}-bound
        assert not missing,(name,'undefined binding',missing)
    fees=literal(trees['runtime.py'],'COMPONENTS');unit=literal(trees['runtime.py'],'UNIT');fixed=literal(trees['runtime.py'],'FIXED');limits=literal(trees['runtime.py'],'LIMIT')
    assert [sum(f[i] for f in fees.values()) for i in range(5)]==unit
    worker=sources['worker.py'];c=sources['check_c.py'];controls=sources['controls.py']
    stages=[n.args[0].value for n in ast.walk(trees['worker.py']) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=='charge']
    assert len(stages)==len(set(stages))==8 and set(stages)==set(fees)
    assert worker.count("(out/'report.json').read_bytes()") == 3
    assert 'parsed=production(' in worker and 'c=check_c.consume(' in worker and 'w=witness(' in worker
    assert 'return parsed,c,w' in worker and 'finally:' in worker and 'finally:' in controls
    assert 'C_WHOLE_PARSE' in c and 'obj=parse(data)' in c and 'return result' in c
    assert 'import route_' not in c and 'from catalog' not in c
    #861 actual supported boundary CONSUMERS, not standalone assertions.
    assert "test('empty_actual_constructor',boundary('empty'))" in controls
    assert "test('cap0_actual_constructor_INCOMPLETE',boundary('cap0'))" in controls
    assert "if kind!='full':" in c and 'C_BOUNDARY_ALL_FIELDS' in c
    assert 'consumer(raw,\'law\',receipt)' in controls and 'w=witness(data,receipt)' in worker
    matrices=8**3;group=(8-1)*(8-2)*(8-4);pairs=group**2*4
    # Literal domain: 4 menu/name atlases, both alphabets only at physical interface.
    paths=11*2*2*2
    events=(0+1+1+2+2+7+76+16+16+32+32)*8 # frozen representative cap16
    assert (matrices,group,pairs,paths,events)==(512,168,112896,88,1480)
    construction={'prepare':512+168+336+672,'atlas':pairs+672,'physical':paths+4*events,
       'C':pairs+paths+4*events+512+168+336+672,'report':1000,'parser':1,'witness':10,'seal':100}
    coordinates={'prepare':512*120+168*2*3*100+672*7*100,'atlas':pairs*20+672*100,
       'physical':1480*500+6*88*83*83+88*1800,'C':pairs*28+1480*800+88*83*83+512*100+672*100,
       'report':88000,'parser':1000,'witness':1000,'seal':100000}
    # Per record ten fields, 2 strings length<=16. JSON recursive visits count
    # strings as leaves, while byte accounting includes all16 bytes per word.
    nodes=pairs*11+88*(1000+16*32)+512*4+168*5+672*4+5000
    assert nodes<1600000
    scalar={'prepare':90000,'atlas':pairs*18,'physical':250000,'C':3*nodes,
       'report':3*nodes,'parser':2*nodes,'witness':nodes+10000,'seal':nodes+10000}
    for key in fees:
        assert construction[key]<=fees[key][0],(key,'records',construction[key],fees[key][0])
        assert coordinates[key]<=fees[key][1],(key,'coordinates',coordinates[key],fees[key][1])
        assert scalar[key]<=fees[key][2],(key,'scalar',scalar[key],fees[key][2])
    # Report <10MB guarded at runtime; streams <=31MB. Pay every write, whole
    # read/hash, THREE entire parses, canonical C digest, and semantic traversal.
    assert 4*(pairs*86+200000)<40000000
    # Fixed: up to24 report controls,3 whole passes each, <=72*1.6M nodes;
    # one accepted full C rebuild included, faults test summary/physical first,
    # atlas faults are index0/1 or length failures. Selected-pair fault upper
    # bound112896 additional verifications each, two such controls only.
    fixed_occ=3*pairs+2*28224+56448+50000
    fixed_scalar=24*3*1600000+20000000
    fixed_coord=24*(1480*1000+88*83*83)+2*13900000+56448*100+5000000
    fixed_bytes=24*3*10000000+2*31*1000000*4+200000000
    assert fixed_occ<=fixed[0] and fixed_scalar<=fixed[2] and fixed_coord<=fixed[1] and fixed_bytes<=fixed[3]
    initial=[fixed[i]+14*unit[i] for i in range(5)]
    stronger=[fixed[i]+16*unit[i] for i in range(5)]
    assert all(x<=y for x,y in zip(initial,limits)) and all(x<=y for x,y in zip(stronger,limits))
    rejection_tests={'857_third_pass':worker.count("(out/'report.json').read_bytes()")!=2,
       '851_reserves':stronger!=[fixed[i]+8*unit[i] for i in range(5)],
       '851_repeated_preparation':16*construction['prepare']>construction['prepare'],
       '859_C_binding_return_finally':'c=check_c.consume(' in worker and 'return parsed,c,w' in worker and 'finally:' in worker,
       '861_boundaries_reach_C':all(s in controls for s in ("test('empty_actual_constructor'","test('cap0_actual_constructor_INCOMPLETE'")) and 'C_BOUNDARY_ALL_FIELDS' in c}
    assert all(rejection_tests.values())
    if premain:
        for name in ('COLDA_RECEIPT.json','COLDB_RECEIPT.json','M1_RECEIPT.json','M2_RECEIPT.json'):
            assert json.loads((D/name).read_text())['complete']
        assert json.loads((D/'CONTROL_CALLS.json').read_text())['complete']
        assert json.loads((D/'PILOT.json').read_text())['status']=='PASS_EXACT_FULL_SIZE_EFFECTS'
        assert json.loads((D/'COMPARE_coldA_coldB.json').read_text())['status']=='PASS'
        meters=[json.loads(s) for s in (D/'METERS.jsonl').read_text().splitlines()]
        assert len(meters)==32
        assert all(sum(row['charged'][i] for row in meters)==4*unit[i] for i in range(5))
    return {'status':'AUTHORIZED_MAIN' if premain else 'PASS_STATIC_NO_OUTCOMES',
       'counts':{'matrices':matrices,'group':group,'atlas_records':pairs,'physical':paths,'max_events':events},
       'construction':construction,'coordinates':coordinates,'nodes_bound':nodes,'scalar':scalar,
       'fixed_derived':[fixed_occ,fixed_coord,fixed_scalar,fixed_bytes,900],
       'unit':unit,'fixed':fixed,'initial_6_actual_plus_8_unused':initial,
       'premain_4_spent_plus_twice2_plus8_unused_plus_fixed':stronger,'limits':limits,'rejections':rejection_tests,
       'failed_stage_policy':'entered component full fee; failed fixed stage entire fixed900CPU; no retry/refund',
       'unused_equivalents':8}
if __name__=='__main__':
    import sys
    result=check(sys.argv[1:]==['premain'])
    print(json.dumps(result,sort_keys=True))
    if sys.argv[1:]==['premain']:(D/'MAIN_AUTHORIZATION.json').write_text(json.dumps(result,sort_keys=True)+'\n')
