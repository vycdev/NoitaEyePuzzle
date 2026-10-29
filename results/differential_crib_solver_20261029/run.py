"""Sequential staged driver. Solver child sees inputs only; grading after seals."""
import argparse,hashlib,itertools,json,math,os,subprocess,sys,time
from model import *
from solver import solve

def seal(path,tag):
 b=ROOT.joinpath(path).read_bytes();row={'tag':tag,'path':path,'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b),'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
 with ROOT.joinpath('OUTPUT_SEALS.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
 return row

def known_propagate(packet):
 words={tuple(w):row[-1] for w,row in zip(packet['plaintext'],packet['ciphertext'])};a=packet['params']['a'];n=packet['params']['n']
 read=[words[(a,)] for a in range(a)];actions=[];coverage=[]
 for letter in range(a):
  U=[None]*n
  for w,x in words.items():
   if len(w)>5:continue
   y=words[(letter,)+w]
   assert U[x] in [None,y];U[x]=y
  coverage.append(sum(x is not None for x in U));actions.append(U)
 assert coverage==[n]*a
 return {'read':read,'actions':actions,'coverage':coverage}

def controls():
 clock('before_stage2_control_solving')
 inp=json.loads(ROOT.joinpath('generated/fully_known_input.json').read_text());recovered=known_propagate(inp)
 out=solve({**inp,'id':'fully_known'},30,30,known_actions=recovered)
 save('generated/fully_known_output.json',out);seal('generated/fully_known_output.json','fully_known_before_answer')
 answer=json.loads(ROOT.joinpath('generated/fully_known_answer.json').read_text())
 assert structure(out['key'])==structure(answer);assert out['physical_reencrypt'];assert out['second_status']=='INFEASIBLE'
 # Recovered actions were fixed from data-driven propagation, so the second
 # INFEASIBLE result is a block sanity check, not a separate uniqueness proof.
 # Uniqueness itself follows from all N*A action entries physically exposed.
 answers=json.loads(ROOT.joinpath('generated/control_answers.json').read_text());checks=[];classchecks=0
 for label,k in [('base',answers['base']['key']),('wrong_key',answers['wrong_key']),('no_edit',answers['no_edit']['key'])]:
  complement=[x for x in range(k['n']) if x not in k['read']]
  for tail in itertools.combinations(complement,k['n']//2-k['a']):
   assert class_certificate(k,k['read']+list(tail));classchecks+=1
  checks.append({'name':label,'class_partitions':math.comb(k['n']-k['a'],k['n']//2-k['a'])})
 w=json.loads(ROOT.joinpath('generated/control_same_source_wrong_key.json').read_text());c=json.loads(ROOT.joinpath('generated/control_no_edit.json').read_text());s=json.loads(ROOT.joinpath('generated/control_shuffled_pair_alignment.json').read_text())
 assert encode(answers['wrong_key'],answers['base']['plaintext'])==w['ciphertext']
 assert encode(answers['base']['key'],answers['base']['plaintext'])!=w['ciphertext']
 assert encode(answers['no_edit']['key'],answers['no_edit']['plaintext'])==c['ciphertext']
 assert tree(c['ciphertext'])==c['params']['prefix']
 # Differential law against a separate explicit inverse/compose implementation.
 r=rng('law_controls');law=0
 for _ in range(128):
  n=11;k=answers['base']['key'];d=r.sample(range(n),n);e=r.sample(range(n),n);a=r.randrange(k['a']);b=r.randrange(k['a'])
  inv=[d.index(x) for x in range(n)];delta=[inv[e[x]] for x in range(n)];ua=k['actions'][a];ub=k['actions'][b];ia=[ua.index(x) for x in range(n)]
  dn=[d[x] for x in ua];en=[e[x] for x in ub];actual=[dn.index(en[x]) for x in range(n)];expected=[ia[delta[ub[x]]] for x in range(n)]
  assert actual==expected;assert (d[k['read'][a]]==e[k['read'][b]])==(delta[k['read'][b]]==k['read'][a]);law+=1
 result={'verdict':'PASS','meaning':'Implementation/physical controls pass; not a claim all named controls are out-of-model nulls.',
 'three_control_seals':json.loads(ROOT.joinpath('CONTROL_PACKET_SEALS.json').read_text()),'known_reset_messages':126,'known_characters':642,'known_sites_per_action':recovered['coverage'],'known_recovered_action_entries':sum(recovered['coverage']),
 'known_exact_actions':True,'known_CP_status':out['status'],'known_CP_seconds':out['solve_seconds'],
 'class_partition_reconstruction_checks':classchecks,'class_counts':checks,'differential_law_checks':law,
 'same_source_wrong_key':{'valid_alternative_witness':True,'base_key_rejected_by_exact_reencryption':True,'role':'in-model positive/adversarial-key control'},
 'no_edit':{'valid_planted_witness':True,'opening_tree_preserved':True,'role':'degeneracy positive'},
 'shuffled_alignment':{'same_complete_labels':True,'returns_recomputed':s['returns']==observations(s['ciphertext']),'role':'distortion control; no assumed UNSAT'},
 'no_readable_output':'Anonymous synthetic symbols only.'}
 save('CONTROLS_PASS.json',result);clock('stage2_controls_pass_checkpoint');print(json.dumps(result))

def generate(n):
 assert json.loads(ROOT.joinpath('CONTROLS_PASS.json').read_text())['verdict']=='PASS'
 clock('before_stage3_generation_N'+str(n));p=params(n);answers={};manifest=[]
 for i in range(4):
  ident=142100000+(n-11)*100+i;packet,answer=plant(p,ident);answers[str(ident)]=answer
  inp=f'generated/N{n}_{i}_plant_input.json';save(inp,packet);manifest.append({'case':i,'kind':'plant','input':inp,'id':str(ident)})
  # Preserve source, destroy common key across bodies. These are actual nulls,
  # unlike one alternative shared key with the same source.
  r=rng('null_keys',n,i);ct=[]
  for row in answer['plaintext']:ct.append(encode(make_key(p,r),[row])[0])
  null={**packet,'id':str(ident)+'_independent_keys','ciphertext':ct,'returns':observations(ct)}
  inp=f'generated/N{n}_{i}_independent_keys_input.json';save(inp,null);manifest.append({'case':i,'kind':'independent_keys','input':inp,'id':null['id']})
  null=json.loads(json.dumps(packet));null['id']=str(ident)+'_shuffled';r=rng('null_alignment',n,i)
  # Leave deterministic shared openings/forks intact so rejection cannot rely
  # merely on the supplied prefix tree. The rest is alignment-distorted.
  opens=[max(lcp(packet['ciphertext'][j],row) for j in range(9) if j!=body) for body,row in enumerate(packet['ciphertext'])]
  for body,row in enumerate(null['ciphertext']):
   at=opens[body]+1;tail=row[at:];d=r.randrange(1,len(tail));row[at:]=tail[d:]+tail[:d]
  null['returns']=observations(null['ciphertext']);inp=f'generated/N{n}_{i}_shuffled_input.json';save(inp,null);manifest.append({'case':i,'kind':'shuffled','input':inp,'id':null['id']})
 save(f'generated/N{n}_answers.json',answers);save(f'N{n}_INPUT_SEALS.json',{'manifest':[{**x,'sha256':hashlib.sha256(ROOT.joinpath(x['input']).read_bytes()).hexdigest()} for x in manifest]})
 clock('stage3_generation_checkpoint_N'+str(n));print(json.dumps({'n':n,'plants':4,'nulls':8,'params':p}))

def run(n):
 manifest=json.loads(ROOT.joinpath(f'N{n}_INPUT_SEALS.json').read_text())['manifest'];rows=[]
 for item in manifest:
  clock('before_pilot_case_'+item['id']);dst=item['input'].replace('_input.json','_output.json');p=ROOT.joinpath(dst)
  if p.exists():raise RuntimeError('refuse output overwrite '+dst)
  args=[sys.executable,str(ROOT/'solver.py'),item['input'],dst,'--seconds','120']
  if item['kind']=='plant':args+=['--second-seconds','60']
  subprocess.run(args,check=True,env={**os.environ,'OMP_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1','MKL_NUM_THREADS':'1','VECLIB_MAXIMUM_THREADS':'1'},timeout=600)
  pin=seal(dst,item['id']);out=json.loads(p.read_text());rows.append({**item,'output':dst,'output_seal':pin,'status':out['status'],'solve_seconds':out.get('solve_seconds',0),'build_seconds':out.get('build_seconds',0)})
  save(f'N{n}_RUN_CHECKPOINT.json',{'sealed':rows,'answers_loaded':False})
 # ALL outputs are sealed before any answer is loaded here.
 answers=json.loads(ROOT.joinpath(f'generated/N{n}_answers.json').read_text());success=0;nullw=0;evals=[]
 for item in rows:
  out=json.loads(ROOT.joinpath(item['output']).read_text());ok='key' in out
  row={k:v for k,v in item.items() if k not in ['input','output_seal']};row['legal_witness']=ok
  if item['kind']=='plant':
   truth=answers[item['id']];row['planted_structure_recovered']=ok and structure(out['key'])==structure(truth['key']);success+=row['planted_structure_recovered']
   row['class_partition_count_per_physical_key']=class_count(params(n));row['class_partition_bits']=math.log2(class_count(params(n)))
   row['physical_structures_certified_lower_bound']=2 if 'second_witness' in out else (1 if ok else 0)
   row['physical_structure_count_exact']=out.get('second_status')=='INFEASIBLE';row['full_class_size_exact']=False
  else:row['null_witness']=ok;nullw+=ok
  evals.append(row)
 result={'n':n,'plants':4,'matched_nulls':8,'structure_recoveries':success,'null_witnesses':nullw,'rung_pass':success>=3 and nullw==0,'rows':evals,
 'interpretation':'Timeouts fail the recovery rung but are UNKNOWN for exclusion. Zero null witnesses after caps is not proof null infeasibility.'}
 save(f'N{n}_RESULT.json',result);clock('stage3_N'+str(n)+'_checkpoint');print(json.dumps(result))

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('stage',choices=['controls','generate','run']);ap.add_argument('--n',type=int,default=11);args=ap.parse_args()
 {'controls':controls,'generate':lambda:generate(args.n),'run':lambda:run(args.n)}[args.stage]()
