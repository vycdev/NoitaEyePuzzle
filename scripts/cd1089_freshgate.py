"""Correct a detected seed collision before any actual puzzle-input access."""
from cd1089_sources import *
from cd1089_solver import solve
# Same run/grade mechanics, with the gate predicate recognizing this fresh phase.
ns=globals();tree=ast.parse((ROOT/'scripts/cd1089_ladder.py').read_text())
for node in tree.body:
 if isinstance(node,ast.FunctionDef)and node.name in ['run','grade']:
  src=ast.unparse(node).replace("phase != 'gate'","phase != 'freshgate'").replace("phase == 'gate'","phase == 'freshgate'")
  exec(compile(src,'frozen_gate_mechanics1089','exec'),ns)

def freeze():
 clock('seed_collision_correction_before');assert not(R/'EYE_ACCESS1089.json').exists()
 old=[]
 for p in sorted(R.glob('*_INPUT_SEAL1089.json')):
  x=read(p)
  if 'phase'in x:old.extend(c['seed']for c in x['cases'])
 new=[1089600000+1000*r+i for r in range(6)for i in range(4)];assert not set(old)&set(new)
 books=sources(6,'freshgate')
 write(R/'FRESH_GATE_FREEZE1089.json',dict(before_all_corrected_gate_plants=True,gate_seed=1089600000,source_slot=6,source=pin(R/'SOURCE_freshgate1089.json'),seeds=new,disjoint_from_all_old_case_seeds=True,model=pin(ROOT/'scripts/cd1089_models.py'),solver=pin(ROOT/'scripts/cd1089_solver.py'),source_law=pin(ROOT/'scripts/cd1089_source.py'),implementation=pin(Path(__file__)),cap_seconds=300,workers=1,threads=1,nulls='Same strict1084 law: four wrong-crib and four true-shaped-crib nulls. Same first exact SAT selection and >=1007/1027 plus constructive equivalence in3/4; all nulls EMPTY or semantically unreadable, caps unresolved. No selector or solver tuning.',Lstar='Use each already-frozen shortest passed pilot rung without changing any pilot result.',reason='Original gate_seed1089200000 equals middle pilot_seed1089100000+100000. Texts/books differed but keys repeated, so every original gate loses fresh-gate credit. This is the first valid independent gate, not a retry of a failed valid gate.'))
 write(R/'GATE_FRESHNESS_CORRECTION1089.json',dict(before_any_Eye_access=True,old_gate_seed=1089200000,old_middle_seed=1089200000,new_gate_seed=1089600000,new_books=[b['book']for b in books],original_gates='Preserved under original paths as nonfresh diagnostics; no authorization credit.',all_old_case_seeds=sorted(set(old)),new_case_seeds=new,freeze=pin(R/'FRESH_GATE_FREEZE1089.json')))
 checkpoint('revoke nonfresh gate credit and freeze disjoint keys and books before corrected gates')

def prepare(name,rung):
 f=read(R/'FRESH_GATE_FREEZE1089.json');books=read(R/'SOURCE_freshgate1089.json')['books'];m=recipe(name);shape=SHAPES[rung];cases=[];ri=ADMITTED.index(name)
 for i,b in enumerate(books):
  seed=f['gate_seed']+1000*ri+i;ap=G/f'answers/{name}_freshgate{rung}_{i}.json';ip=G/f'inputs/{name}_freshgate{rung}_{i}.json'
  try:
   x=plant(name,seed,b,ap);crib=crib_of(x['plaintext'],shape);write(ip,dict(ciphertext=x['ciphertext'],crib=crib,recipe=m));nulls=[]
   for kind in ['wrong','true']:
    child,cert=make_null(m,x['ciphertext'],seed+5000+(kind=='true')*10000,truth=None);nc=wrong_crib(x['plaintext'],shape,seed+7000)if kind=='wrong'else crib;np_=G/f'inputs/{name}_freshgate{rung}_{i}_null_{kind}.json';cp=R/f'FRESHGATE_NULLCERT_{name}_{i}_{kind}1089.json';write(np_,dict(ciphertext=child,crib=nc,recipe=m));write(cp,cert);nulls.append(dict(kind=kind,input=pin(np_),certificate=pin(cp)))
   cases.append(dict(i=i,seed=seed,book=b['book'],input=pin(ip),answer=pin(ap),source_pass=True,nulls=nulls))
  except RuntimeError as e:cases.append(dict(i=i,seed=seed,book=b['book'],source_pass=False,error=str(e)))
 write(R/f'{name}_freshgate{rung}_INPUT_SEAL1089.json',dict(recipe=name,rung=rung,phase='freshgate',shape=shape,cases=cases,before_solving=True,freeze=pin(R/'FRESH_GATE_FREEZE1089.json')))

def recipe_run(name):
 clock('corrected_gate_before',recipe=name);old=read(R/f'STATUS_{name}1089.json');rung=old['rung'];assert rung is not None
 sp=R/f'STATUS_{name}_NONFRESH1089.json'
 if not sp.exists():write(sp,old)
 prepare(name,rung);run(name,rung,'freshgate')
 subprocess.run([PY,'scripts/cd1089_freshgate.py','grade',name,str(rung)],check=True)
 g=read(R/f'{name}_freshgate{rung}_GRADE1089.json');old.update(gated=g['passed'],verdict='GATED'if g['passed']else'GATE_FAIL',gate_phase='freshgate',gate_successes=g['successes'],gate_null_empty=sum(n['empty']for n in g['nulls']),gate=pin(R/f'{name}_freshgate{rung}_GRADE1089.json'),prior_nonfresh_gate=pin(sp));write(R/f'STATUS_{name}1089.json',old);clock('corrected_gate_complete',recipe=name,passed=g['passed'],successes=g['successes'])

def serial(names):
 for name in names:recipe_run(name)

def audit_keys():
 old={};fresh={};old_duplicate_pairs=[];fresh_count=0
 for seal in sorted(R.glob('*_INPUT_SEAL1089.json')):
  x=read(seal)
  if x.get('phase')not in ['pilot','gate','freshgate']:continue
  output=R/seal.name.replace('_INPUT_SEAL','_OUTPUT_SEAL');assert output.exists(),('Answers remain closed until cohort sealed',seal.name)
  for c in x['cases']:
   if not c['source_pass']:continue
   ans=read(ROOT/c['answer']['path']);key=hashlib.sha256(canon(dict(recipe=x['recipe'],naming=ans['naming'],classmap=ans['classmap'])).encode()).hexdigest();label=seal.stem+':'+str(c['i'])
   if x['phase']=='freshgate':
    assert key not in fresh;fresh[key]=label;fresh_count+=1
   else:
    if key in old:old_duplicate_pairs.append([old[key],label])
    old[key]=label
 assert not(set(old)&set(fresh))
 newbooks=read(R/'SOURCE_freshgate1089.json')['books'];prior=[]
 for source in R.glob('SOURCE_*1089.json'):
  if source.name!='SOURCE_freshgate1089.json':prior+=read(source)['books']
 def fingerprints(b):return{b['raw']['sha256'],b['normalized']['sha256'],b['collapsed_sha256'],b['normalized_newline_sha256']}
 oldhash=set().union(*(fingerprints(b)for b in prior));seen=set()
 for b in newbooks:
  hh=fingerprints(b);assert not hh&oldhash and not hh&seen;seen|=hh
 write(R/'KEY_FRESHNESS1089.json',dict(status='PASS',fresh_successfully_generated_cases=fresh_count,all_corrected_keys_distinct_from_old_and_each_other=True,fresh_keys=fresh,old_duplicate_key_pairs=old_duplicate_pairs,corrected_books_disjoint_by_ID_and_all_four_hash_views=True,new_books=[b['book']for b in newbooks],scope='Post-seal literal key identity audit; disjoint seed identities and new book slot were already frozen before every corrected draw. Original repeated-key gates receive zero authorization credit.'))

def reconcile():
 clock('corrected_stage2_reconcile_before');audit_keys();rows=[read(R/f'STATUS_{n}1089.json')for n in ADMITTED]
 for r in rows:
  if r['rung']is not None:assert r.get('gate_phase')=='freshgate',(r['recipe'],'missing valid fresh gate')
 old=R/'LADDER1089.json'
 if old.exists()and not(R/'LADDER_NONFRESH1089.json').exists():write(R/'LADDER_NONFRESH1089.json',read(old))
 write(old,dict(recipes=rows,gated=[r['recipe']for r in rows if r.get('gated')],eye_calls=0,gate_phase='freshgate',freshness_correction=pin(R/'GATE_FRESHNESS_CORRECTION1089.json')))
 checkpoint('stage2 corrected independent gates sealed and graded before Eye access')
if __name__=='__main__':
 if sys.argv[1]=='freeze':freeze()
 elif sys.argv[1]=='serial':serial(sys.argv[2:])
 elif sys.argv[1]=='grade':grade(sys.argv[2],int(sys.argv[3]),'freshgate')
 elif sys.argv[1]=='reconcile':reconcile()
