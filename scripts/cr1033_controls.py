from cr1033_models import *
from cr1033_physical import physical,geometry,forced_root
clock('stage1_before')
models=read(R/'PRICING1033.json')['admitted'];summaries=[];allrows=[];allfaults=[];full=[];exposed=[];tablechecks=[]
for model in models:
 try:
  clock('stage1_rule_before',model=model)
  n,a=7,3;table(model,n,a)
  fixtures=[]
  for i in range(12):
   rng=random.Random(1033100000+100*RULES.index(model)+i);w=[rng.randrange(a),rng.randrange(a),0,0];q=list(range(n));rng.shuffle(q)
   text=[[rng.randrange(a)for _ in range(6+j)]for j in range(3)];ct=physical(model,n,a,w,q,text=text)[1]
   if i%4==3:ct[-1][-1]=(ct[-1][-1]+1)%n
   fixtures.append(packet(ct,text,a,n))
  brute,bc=batch('brute_'+model,model,fixtures,independent=True,brute=True);got,gc=batch('tiny_'+model,model,fixtures)
  for i,(b,g)in enumerate(zip(brute,got)):
   assert b['status']==g['status']=='ROOT_CENSUS'and b['words']==g['words']==9
   assert b['survivor_ids']==g['survivor_ids'],('FALSE_DEATH_OR_EXTRA_ROOT',model,i,b,g)
  allrows.append(dict(model=model,complete_sets=12,brute=bc,census=gc,results=[dict(case=i,roots=b['survivor_ids'],complete_keys=b['complete_keys'])for i,b in enumerate(brute)]))
  for mutant in ['inverse_pull','identity_zero','swapped_letters']:
   table(model,n,a,mutant);bad,rec=batch('fault_brute_'+model+'_'+mutant,model,fixtures,independent=True,brute=True,mutant=mutant)
   chosen=next((i for i,(x,y)in enumerate(zip(brute,bad))if x['survivor_ids']!=y['survivor_ids']),None)
   assert chosen is not None,('INSENSITIVE_FAULT',model,mutant)
   out,crec=batch('fault_'+model+'_'+mutant,model,[fixtures[chosen]],mutant=mutant)
   assert out[0]['survivor_ids']==bad[chosen]['survivor_ids']and out[0]['survivor_ids']!=brute[chosen]['survivor_ids']
   allfaults.append(dict(model=model,fault=mutant,case=chosen,caught=True,normal_roots=brute[chosen]['survivor_ids'],mutant_roots=bad[chosen]['survivor_ids'],brute=rec,census=crec))
  # Independent physical-coordinate comparison of every full-size action row.
  data=tablepath(model).read_bytes();offset=0
  for x,k in itertools.product(range(27),repeat=2):
   rs,chart,moves=geometry(model,83,27,x,k);hi=[chart.index(v)for v in range(83)]
   for move in moves:
    inv=[move.index(v)for v in range(83)];want=bytes(hi[inv[chart[p]]]for p in range(83));assert data[offset:offset+83]==want;offset+=83
  assert offset==len(data);tablechecks.append(dict(model=model,table=pin(tablepath(model)),rows=27**3,physical_equality=True))
  if model in['PRETURN','RESERVEWEAVE']:
   oldtab=OG/f'{model}_N83_A27_normal.actions';assert oldtab.read_bytes()==data
  # Fresh supplied-source controls only; not a blinded recovery pilot.
  tests=[];true_words=[]
  source=read(OG/'answers/control_PRETURN_0.json')['text']
  for i in range(4):
   rng=random.Random(1033110000+100*RULES.index(model)+i);w=[rng.randrange(27),rng.randrange(27),0,0];q=list(range(83));rng.shuffle(q)
   ct=physical(model,83,27,w,q,text=source)[1];assert physical(model,83,27,w,q,ct=ct)[0]==source
   p=packet(ct,[b[:s]for b,s in zip(source,SHAPE)]);tests.append(p);true_words.append(27*w[0]+w[1]);write(G/f'answers/truth_{model}_{i}.json',dict(text=source,w=w,q=q,ct=ct))
  out,rec=batch('full_'+model,model,tests);ind,irec=batch('full_ind_'+model,model,tests,independent=True)
  assert all(o['status']=='ROOT_CENSUS'and t in o['survivor_ids']and o['survivor_ids']==b['survivor_ids']for o,b,t in zip(out,ind,true_words))
  full.append(dict(model=model,true_keywords=true_words,results=out,census=rec,independent=irec,reencrypted_characters=4*1027))
  summaries.append(dict(model=model,status='PASS',reduced_sets=12,faults=3,full_truths=4))
 except Exception as e:
  summaries.append(dict(model=model,status='FAILED_CONTROL',error=repr(e)))
  write(R/'CONTROL_FAILURE_'+model+'1033.json',summaries[-1])
 write(R/'CONTROLS1033.json',dict(status='IN_PROGRESS',summaries=summaries,reduced=allrows,faults=allfaults,full=full,tables=tablechecks))
# Replay the eight1032 exposed ordinary parents under their own rule and A4.
# Source/key answers here were already exposed by1032; no new gate credit.
for model in ['PRETURN','RESERVEWEAVE','BASE']:table(model,83,30);table(model,83,27)
legacy=dict(functools=functools);definitions(ROOT/'scripts/m77_1032_recount.py',['geometry','forced_root'],legacy)
jobs=read(OLD/'PILOT_INPUT_SEAL1032.json')['jobs']
for j in jobs:
 if j['kind']!='plant':continue
 p=read(j['path']);ans=read(j['answer']);assert sha(j['path'])==j['sha256']and sha(j['answer'])==j['answer_sha256']
 model=j['model'];a=j['A'];pp=packet(p['ct'],p['cr'],a)
 out,rec=batch('exposed_'+j['name'],model,[pp]);base,brec=batch('A4_'+j['name'],'BASE',[pp]);ind,irec=batch('exposed_ind_'+j['name'],model,[pp],independent=True)
 expected=[a*x+k for x,k in itertools.product(range(a),repeat=2)if legacy['forced_root'](model,p,x,k)];wrong=[a*x+k for x,k in itertools.product(range(a),repeat=2)if legacy['forced_root']('BASE',p,x,k)]
 assert expected==out[0]['survivor_ids']==ind[0]['survivor_ids']and len(expected)==1 and a*ans['w'][0]+ans['w'][1]in expected
 assert wrong==base[0]['survivor_ids']==[]
 exposed.append(dict(model=model,A=a,case=j['case'],own_roots=expected,A4_roots=wrong,census=rec,A4=brec,independent=irec,pinned1032_checker=True))
passing=[s['model']for s in summaries if s['status']=='PASS']
write(R/'CONTROLS1033.json',dict(status='PASS'if len(passing)==len(models)else'PARTIAL_FAILED_CONTROL',passing_rules=passing,summaries=summaries,reduced=allrows,faults=allfaults,full=full,tables=tablechecks,exposed1032=exposed,scope='Complete root answer sets checked against complete-key brute force on full-crib tiny packets. Every surviving full-size root is only forced-propagation compatible, not asserted extendible to a legal complete key. Root death is a necessary contradiction. No language or naming branches.'))
clock('stage1_complete',passing=passing,exposed=len(exposed))
