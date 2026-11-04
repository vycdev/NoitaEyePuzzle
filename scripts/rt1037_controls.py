"""Independent exhaustive reduced controls and permitted physical oracle."""
from rt1037_run import *
from rt1037_physical import *
import ast
import random

clock('stage1 independent controls')
subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/rt1037_engine.cpp'),'-o',str(G/'engine')],check=True)
write(R/'BUILD1037.json',dict(source=pin(ROOT/'scripts/rt1037_engine.cpp'),
      physical=pin(ROOT/'scripts/rt1037_physical.py'),binary=pin(G/'engine'),model=pin(MODEL),
      command='clang++ -O3 -std=c++17 scripts/rt1037_engine.cpp -o results/cl_redteam_1037_20261104/generated/engine',
      fitness_detail='sum decoded depth and language over each reset body to its first invalid reader; prefixes/forced continuations included',
      native_clock='steady_clock includes LM loading/setup/census/annealing',
      schedule='SPEC1037; mt19937_64 per-root seed xor (id+1)*0x9e3779b97f4a7c15'))
results=[];packets=[];allrows=[]
for i in range(12):
    rng=random.Random(1037100000+i)
    w=[rng.randrange(2) for _ in range(4)];q=list(range(6));rng.shuffle(q)
    text=[[rng.randrange(2) for _ in range(4+i%3)] for b in range(2+i%2)]
    packet=dict(n=6,a=2,cipher=encrypt(text,w,q,6,2),crib=[x[:i%3] for x in text],domains=[list(range(2))]*4,q=[-1]*6)
    packets.append(packet);write(G/f'control{i}_packet.json',packet)
    oracle=brute(packet);expected_roots=python_roots(packet)
    rows,s=solve(f'control{i}',packet,mode=2,cap=30,seed=1037100000+i)
    allrows.append(s)
    actual=set()
    for row in rows:
        if row['type']!='witness':continue
        text2=decode(packet['cipher'],row['keyword'],row['q'],6,2)
        actual.add((tuple(row['keyword']),tuple(row['q']),tuple(map(tuple,text2)) if text2 else None))
    root=next(r for r in rows if r['type']=='roots')
    result=dict(case=i,complete_answers=len(oracle),roots=len(expected_roots),
                answers_equal=actual==oracle,roots_equal=root['rows']==[list(x) for x in expected_roots],summary=s)
    results.append(result)
    if not result['answers_equal'] or not result['roots_equal'] or s['status']=='UNRESOLVED':
        write(R/'CONTROLS1037.json',dict(status='FAILED_CONTROL',first_divergence=result,
              expected_only=repr(list(oracle-actual)[:1]),actual_only=repr(list(actual-oracle)[:1]),results=results))
        raise RuntimeError('FAILED_CONTROL reduced case '+str(i))

faults=[]
for fault in (1,3,4):
    caught=False
    for i,packet in enumerate(packets):
        rows,s=solve(f'fault{fault}_candidate{i}',packet,mode=2,cap=30,seed=1037101000+fault*100+i,fault=fault)
        allrows.append(s)
        actual={(tuple(r['keyword']),tuple(r['q'])) for r in rows if r['type']=='witness'}
        expected={(w,q) for w,q,_ in brute(packet)}
        if actual!=expected:
            faults.append(dict(fault=fault,selected_case=i,caught=True,
                         missing=len(expected-actual),extra=len(actual-expected),summary=s));caught=True;break
    if not caught:
        write(R/'CONTROLS1037.json',dict(status='FAILED_CONTROL',first_divergence='UNCAUGHT_FAULT',fault=fault,results=results,faults=faults))
        raise RuntimeError('FAILED_CONTROL uncaught injected fault')

# Extract only pure physical oracle functions, avoiding all module top-level
# imports, directory creation and historical controller/status helpers.
oraclefile=ROOT/'scripts/clrt992_common.py'
tree=ast.parse(oraclefile.read_text())
defs=[node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name in ('physical_actions','encrypt','decode')]
namespace={};exec(compile(ast.Module(body=defs,type_ignores=[]),str(oraclefile),'exec'),namespace)
truths=[]
for i in range(20):
    rng=random.Random(1037110000+i);w=[rng.randrange(27) for _ in range(4)];q=list(range(83));rng.shuffle(q)
    text=[[rng.randrange(27) for _ in range(40+i)] for _ in range(9)]
    new=encrypt(text,w,q);old=namespace['encrypt'](text,w,q)
    result=dict(case=i,characters=sum(map(len,text)),equal=new==old,new_roundtrip=decode(new,w,q)==text)
    truths.append(result)
    if not all((result['equal'],result['new_roundtrip'])):
        write(R/'CONTROLS1037.json',dict(status='FAILED_CONTROL',first_divergence=result,results=results,faults=faults))
        raise RuntimeError('FAILED_CONTROL physical truth '+str(i))

write(R/'CONTROLS1037.json',dict(status='FINITE_AND_PHYSICAL_PASS_EXPOSED_PENDING',reduced=results,faults=faults,
      physical_truths=truths,oracle=pin(oraclefile),no_oracle_top_level_executed=True,
      exhaustive_nominal_keys=12*16*720,exposed=[]))
seal('CONTROL_OUTPUT_SEAL1037',allrows)
clock('stage1 finite and physical controls passed')
