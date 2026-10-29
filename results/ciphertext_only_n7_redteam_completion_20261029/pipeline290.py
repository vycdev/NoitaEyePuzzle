"""Step 290 single-worker, sealed-data N7 controller and independent evaluator."""
import os
for x in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[x]='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import collections,copy,hashlib,itertools,json,math,random,signal,subprocess,sys,time
from fractions import Fraction as Q
from pathlib import Path
from check290 import ROOT,REPO,clock,legal,encode,decode,align
from mass290 import coefficient,canonical,split,read_stream,compare
from common import history

def save(path,v):
 p=ROOT/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
def read(path):return json.loads((ROOT/path).read_text())
def hashfile(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def seal(name,paths):
 save(name,{'files':{str(p.relative_to(ROOT)):hashfile(p) for p in paths},'checkpoint':clock(name)})
def verify_seal(name):
 s=read(name)
 for path,h in s['files'].items():assert hashfile(ROOT/path)==h,(name,path)
def flat(rows):return tuple(v for row in rows for v in row)
def null_for(packet,tag):
 rng=random.Random(tag);n=packet['params']['n'];out=[]
 for row in packet['ciphertext']:
  r=row[:7]
  for _ in row[7:]:
   v=rng.randrange(n-1);r.append(v+(v>=r[-1]))
  out.append(r)
 return {'tag':tag,'params':packet['params'],'ciphertext':out}

def generate(tags,nulltags,stage):
 oracle=history();files=[]
 for tag,ntag in zip(tags,nulltags):
  p,ct,answer=oracle.make_case(7,4,tag);packet={'tag':tag,'params':p,'ciphertext':ct}
  assert sum(p['lengths'])==468 and legal(answer['key']) and encode(answer['key'],answer['plaintext'])==ct
  null=null_for(packet,ntag)
  assert oracle.old.tree(null['ciphertext'])==p['prefix']
  assert all(x!=y for row in null['ciphertext'] for x,y in zip(row,row[1:]))
  for name,value in [(f'generated/solver/{tag}.input.json',packet),(f'generated/solver/{ntag}.input.json',null),(f'generated/evaluator/{tag}.answer.json',answer)]:
   save(name,value);files.append(ROOT/name)
 seal(stage+'_INPUT_SEAL.json',files)

def execute(packet_path,stem,seed,whole=180,native=60,command=None):
 """One subprocess attempt. On timeout/nonzero replace any partial result with explicit failure."""
 clock(stem+'_worker_before');start=time.monotonic()
 out=ROOT/f'generated/solver/{stem}.output.json'
 assert not out.exists(),'no case reruns'
 command=command or [sys.executable,'-B',str(ROOT/'solver270.py'),packet_path,stem,'--cap',str(native),'--seed',str(seed)]
 status='completed';err=''
 child=subprocess.Popen(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True,env={**os.environ,'TMPDIR':str(ROOT/'generated/tmp')})
 try:
  stdout,stderr=child.communicate(timeout=whole)
  if child.returncode:status='nonzero';err=stderr[-4000:]
 except subprocess.TimeoutExpired as exc:
  os.killpg(child.pid,signal.SIGKILL);child.communicate();status='timeout';err=str(exc)
 elapsed=time.monotonic()-start
 if status!='completed':
  # A partial or late output can never be accepted.
  if out.exists():out.unlink()
  save(f'generated/solver/{stem}.output.json',{'tag':int(stem) if stem.isdigit() else stem,'accepted':False,'selected_text':None,'selected_key':None,'classes':[],'stats':{},'seconds':elapsed,'failure':status,'stderr':err})
 else:
  assert out.exists(),'completed worker missing output'
  result=json.loads(out.read_text());assert result['tag']==int(stem)
  result['controller_seconds']=elapsed;result['failure']=None;save(f'generated/solver/{stem}.output.json',result)
 return status

def validate_output(packet,result):
 p=packet['params'];ct=packet['ciphertext'];assert result['tag']==packet['tag']
 assert isinstance(result['accepted'],bool) and result['accepted']==(result['selected_text'] is not None)
 if result['failure']:
  assert not result['accepted'] and result['selected_key'] is None and not result['classes'];return
 seen=set()
 for row in result['classes']:
  t=tuple(row['plaintext']);assert len(t)==468 and canonical(t)==t and t not in seen;seen.add(t)
  assert Q(row['source'])>=0 and Q(row['discovered_key_mass'])>0 and Q(row['weight'])==Q(row['source'])*Q(row['discovered_key_mass'])
  assert row['hits']>=row['witnesses']>=1
 if result['accepted']:
  t=flat(result['selected_text']);key=result['selected_key']
  assert canonical(t)==t and legal(key) and encode(key,result['selected_text'])==ct and decode(key,ct)==result['selected_text']
  positive={tuple(x['plaintext']):Q(x['weight']) for x in result['classes'] if Q(x['weight'])>0}
  assert t in positive
  balls={x:sum((v for y,v in positive.items() if align([x],[y],3)['distance']<=9),Q()) for x in positive}
  assert t==min(x for x in balls if balls[x]==max(balls.values()))
 else:assert result['selected_key'] is None and all(Q(x['weight'])==0 for x in result['classes'])

def canonical_alignment(al, a, lengths):
 # This is the sole JSON boundary for the alignment certificate; validate
 # types and domains before converting the permutation to its wire list.
 if set(al) != {'permutation_guess_to_truth','residual_coordinates','distance','contingency'}: raise ValueError('alignment schema')
 perm=al['permutation_guess_to_truth']
 if not isinstance(perm,(list,tuple)) or len(perm)!=a or any(type(x) is not int for x in perm) or sorted(perm)!=list(range(a)): raise ValueError('permutation')
 coords=al['residual_coordinates']; counts=al['contingency']; dist=al['distance']
 if type(dist) is not int or dist<0 or not isinstance(coords,list) or len(coords)!=dist: raise ValueError('distance')
 if any(not isinstance(x,list) or len(x)!=2 or any(type(v) is not int for v in x) or not (0<=x[0]<len(lengths) and 0<=x[1]<lengths[x[0]]) for x in coords): raise ValueError('coordinate')
 if coords!=sorted(coords) or len({tuple(x) for x in coords})!=len(coords): raise ValueError('coordinates')
 if not isinstance(counts,list) or len(counts)!=a or any(not isinstance(row,list) or len(row)!=a or any(type(v) is not int or v<0 for v in row) for row in counts): raise ValueError('contingency')
 return {'permutation_guess_to_truth':list(perm),'residual_coordinates':coords,'distance':dist,'contingency':counts}

def evaluate(packet,result,answer):
 validate_output(packet,result);ct=packet['ciphertext'];truth=answer['plaintext'];key=answer['key']
 assert legal(key) and encode(key,truth)==ct and decode(key,ct)==truth
 if not result['accepted']:return {'success':False,'distance':None,'accuracy':0,'certificate':None,'true_class':list(canonical(flat(truth))),'returned_class':None}
 guessed=result['selected_text'];al=canonical_alignment(align(truth,guessed,3),3,[len(x) for x in truth]);dist=al['distance'];total=len(flat(truth));assert total==468
 cert={'alignment':al,'planted_key':key,'planted_text':truth,'returned_key':result['selected_key'],'returned_text':guessed,'ciphertext_sha256':hashlib.sha256(json.dumps(ct,separators=(',',':')).encode()).hexdigest()}
 assert legal(cert['planted_key']) and legal(cert['returned_key']) and encode(cert['planted_key'],cert['planted_text'])==ct and encode(cert['returned_key'],cert['returned_text'])==ct
 return {'success':dist<=9,'distance':dist,'accuracy':(total-dist)/total,'certificate':cert,'true_class':list(canonical(flat(truth))),'returned_class':list(canonical(flat(guessed)))}

def enum(packet,stem):
 p=packet['params'];ct=packet['ciphertext'];q=split(canonical(flat(ct)),p['lengths']);base=ROOT/f'generated/posterior/{stem}'
 base.with_suffix('.input').write_text('7\n'+'\n'.join(' '.join(map(str,[len(row),*row])) for row in q)+'\n')
 start=time.monotonic();cp=subprocess.run([str(ROOT/'generated/posterior_enumerator'),str(base.with_suffix('.input')),str(base.with_suffix('.tsv'))],capture_output=True,text=True,timeout=180,check=True)
 timing=json.loads(cp.stderr);assert timing['key_combinations_containing_first_label']==108380160
 return timing,base.with_suffix('.tsv'),time.monotonic()-start

def compare_pinned_classes(new, path, params, probability):
 # Independent aggregation of the pinned oracle's shared-enumerator stream.
 from prefix import coefficient as pinned_coefficient
 prior=collections.defaultdict(Q)
 for line in path.read_text().splitlines():
  state,encoded,count,*_=line.split('\t'); t=tuple(map(int,encoded))
  prior[t]+=int(count)*pinned_coefficient(7,int(state))*Q(54,35)
 sources={t:probability(params,split(t,params['lengths'])) for t in prior}
 return {'all_class_support':set(prior)==set(new['masses']), 'prior_by_class':dict(prior)==dict(new['masses']), 'source_by_class':sources==new['sources']}

def evaluate_one(tag,isnull):
 oracle=history();from source_probability import probability
 packet=read(f'generated/solver/{tag}.input.json');result=read(f'generated/solver/{tag}.output.json');validate_output(packet,result)
 timing,stream,seconds=enum(packet,str(tag));new=read_stream(stream,packet['params'],packet['ciphertext'],probability,oracle.vector_scorer(packet['params']))
 assert new['counts']==timing['complete_keys']
 if isnull:
  return {'tag':tag,'accepted':result['accepted'],'no_key':timing['complete_keys']==0,'census':timing,'aggregation_empty':not new['post'],'seconds':result.get('controller_seconds',result['seconds']),'oracle_seconds':seconds}
 answer=read(f'generated/evaluator/{tag}.answer.json');grade=evaluate(packet,result,answer)
 # Independent aggregation is closed and hashed BEFORE comparator is called.
 compact={'weights':{''.join(map(str,k)):str(v) for k,v in sorted(new['post'].items())},'key_masses':{''.join(map(str,k)):str(v) for k,v in sorted(new['masses'].items())},'z':str(new['z']),'center':new['center'],'ball':str(new['ball']),'upper':str(new['upper']),'map':new['map'],'map_mass':str(new['map_mass']),'log_error':new['log_error'],'census':timing}
 save(f'generated/posterior/{tag}.independent.json',compact);closed=hashfile(ROOT/f'generated/posterior/{tag}.independent.json')
 old=oracle.posterior(packet['params'],packet['ciphertext'],f'compare{tag}',180);checks=compare(new,old)
 checks.update(compare_pinned_classes(new,ROOT/f'generated/posterior/compare{tag}.tsv',packet['params'],probability))
 pinned_weights={tuple(x['plaintext']):Q(x['posterior']) for x in old['normalized_weights']}
 checks['map_class']=new['map']==min(t for t,v in pinned_weights.items() if v==max(pinned_weights.values()))
 assert all(checks.values()),checks
 discovered={tuple(r['plaintext']):Q(r['weight']) for r in result['classes'] if Q(r['weight'])>0};z=sum(discovered.values(),Q());discovered={k:v/z for k,v in discovered.items()} if z else {}
 full=new['post'];union=set(full)|set(discovered);tv=sum((abs(full.get(t,Q())-discovered.get(t,Q())) for t in union),Q())/2
 true=tuple(grade['true_class']);returned=tuple(grade['returned_class']) if grade['returned_class'] is not None else None
 tp=full.get(true,Q());rp=full.get(returned,Q());assert tp>0
 trueball=sum((v for t,v in full.items() if returned is not None and align([returned],[t],3)['distance']<=9),Q())
 grade.update({'tag':tag,'exact_comparison':checks,'independent_seal':closed,'full_classes':len(new['masses']),'positive_classes':len(full),'discovered_classes':len(result['classes']),'discovered_positive':len(discovered),'all_class_support_equal':set(new['masses'])=={tuple(r['plaintext']) for r in result['classes']},'positive_support_equal':set(full)==set(discovered),'tv':str(tv),'planted_posterior':str(tp),'returned_posterior':str(rp),'map_class':list(new['map']) if new['map'] is not None else None,'map_posterior':str(new['map_mass']),'selected_ball':str(trueball),'oracle_best_ball':str(new['ball']),'oracle_attainable':new['ball']>=Q(49,50),'miss_label':None if grade['success'] else ('information' if returned is not None and rp>=tp else 'search'),'stats':result['stats'],'seconds':result.get('controller_seconds',result['seconds']),'enumerator_seconds':seconds,'source_log_error':new['log_error']})
 return grade

def export(rows,plants,nulls):
 expected=set(plants+nulls);assert len(rows)==len(expected) and {r['tag'] for r in rows}==expected
 for r in rows:
  if r['tag'] in plants:
   assert isinstance(r['success'],bool) and all(r['exact_comparison'].values())
   assert Q(r['tv'])>=0 and Q(r['tv'])<=1
   assert (r['distance'] is not None)==(r['certificate'] is not None)
   if r['certificate'] is not None:assert len(r['certificate']['alignment']['residual_coordinates'])==r['distance']
  else:
   assert isinstance(r['accepted'],bool) and r['no_key']==(r['census']['complete_keys']==0)
   if r['no_key']:assert r['aggregation_empty']
 return {'plants_success':sum(r['success'] for r in rows if r['tag'] in plants),'plants_total':len(plants),'nulls_accepted':sum(r['accepted'] for r in rows if r['tag'] in nulls),'nulls_certified':sum(r['no_key'] for r in rows if r['tag'] in nulls),'nulls_total':len(nulls)}

def verify_rows(rows,plants,nulls):
 summary=export(rows,plants,nulls)
 for r in rows:
  tag=r['tag'];packet=read(f'generated/solver/{tag}.input.json');out=read(f'generated/solver/{tag}.output.json');validate_output(packet,out)
  if tag in plants:
   base=evaluate(packet,out,read(f'generated/evaluator/{tag}.answer.json'))
   if r['certificate'] is not None:
    saved=r['certificate']['alignment']; assert canonical_alignment(saved,3,packet['params']['lengths'])==saved
   for field,value in base.items():assert r[field]==value,(tag,field)
   stored=read(f'generated/posterior/{tag}.independent.json');assert hashfile(ROOT/f'generated/posterior/{tag}.independent.json')==r['independent_seal']
   assert Q(stored['ball'])==Q(r['oracle_best_ball']) and Q(stored['map_mass'])==Q(r['map_posterior'])
   assert stored['census']==r.get('census',stored['census'])
  else:assert r['accepted']==out['accepted']
 return summary

def clean_finalize(stage,plants,nulls):
 verify_seal(stage+'_INPUT_SEAL.json');verify_seal(stage+'_OUTPUT_SEAL.json');rows=read('generated/'+stage+'_ROWS.json')['rows']
 summary=verify_rows(rows,plants,nulls)
 replay_science(rows,plants,nulls)
 save(f'generated/clean/{stage}_SUMMARY.json',summary)
 assert read(f'generated/clean/{stage}_SUMMARY.json')==verify_rows(rows,plants,nulls)
 return summary

def stage_run(stage,plants,nulls,seeds):
 generate(plants,nulls,stage);order=[v for pair in zip(plants,nulls) for v in pair]
 for tag,seed in zip(order,seeds):execute(f'generated/solver/{tag}.input.json',str(tag),seed)
 seal(stage+'_OUTPUT_SEAL.json',[ROOT/f'generated/solver/{tag}.output.json' for tag in order]+[p for tag in order for p in [ROOT/f'generated/solver/{tag}.tsv'] if p.exists()])
 # Nothing below reads evaluator answers or computes posteriors before all outputs seal.
 verify_seal(stage+'_OUTPUT_SEAL.json');rows=[]
 for tag in order:
  clock(f'{stage}_{tag}_evaluation_before');rows.append(evaluate_one(tag,tag in nulls))
 save('generated/'+stage+'_ROWS.json',{'rows':rows,'checkpoint':clock(stage+'_evaluation_done')})
 summary=clean_finalize(stage,plants,nulls);summary['status']='PASS' if summary['plants_success']>=len(plants)-(0 if len(plants)==1 else 1) and summary['nulls_accepted']==0 and summary['nulls_certified']==len(nulls) else 'FAIL'
 save(stage+'_SUMMARY.json',summary);clock(stage+'_complete');return summary

def replay_inputs(plants,nulls,stage):
 oracle=history()
 for tag,ntag in zip(plants,nulls):
  p,ct,answer=oracle.make_case(7,4,tag);assert read(f'generated/solver/{tag}.input.json')=={'tag':tag,'params':p,'ciphertext':ct};assert read(f'generated/evaluator/{tag}.answer.json')==answer
  assert read(f'generated/solver/{ntag}.input.json')==null_for(read(f'generated/solver/{tag}.input.json'),ntag)
 verify_seal(stage+'_INPUT_SEAL.json');verify_seal(stage+'_OUTPUT_SEAL.json')

def validate_discovery(packet,result):
 """Recompute every unique factor witness and exact source mass from its sealed stream."""
 if result['failure']:return
 oracle=history();from source_probability import probability
 path=ROOT/f'generated/solver/{packet["tag"]}.tsv';assert hashfile(path)==result['candidate_sha256']
 classes=collections.defaultdict(lambda:{'mass':Q(),'hits':0,'count':0});unique=set()
 for line in path.read_text().splitlines():
  hits,encoded,ss,rr,ff,*ps=line.split('\t');hits=int(hits);assert hits>0
  identity=(ss,rr,ff,*ps);assert identity not in unique;unique.add(identity)
  S=list(map(int,ss.split(',')));readers=list(map(int,rr.split(',')));region=list(map(int,ff.split(',')));pairs=[];actions=[]
  for p in ps:
   x,y=map(int,p.split(','));pairs.append([[x,y]]);u=S[:];u[x],u[y]=u[y],u[x];actions.append(u)
  key={'n':7,'a':3,'m':1,'S':S,'read':readers,'F':region,'pairs':pairs,'actions':actions,'deck':list(range(7))}
  assert legal(key);text=decode(key,packet['ciphertext']);assert text is not None and encode(key,text)==packet['ciphertext']
  t=canonical(flat(text));assert ''.join(map(str,t))==encoded
  bank=set(readers);inverse=[S.index(x) for x in range(7)];k=sum(inverse[x] not in bank for x in readers);nf=ng=0
  for j,r in enumerate(readers):
   if inverse[r] in bank:continue
   x,y=pairs[j][0];nf+=(x in bank and y in bank);ng+=(x not in bank and y not in bank)
  c=classes[t];c['mass']+=coefficient(100*k+10*nf+ng);c['hits']+=hits;c['count']+=1
 reported={tuple(r['plaintext']):r for r in result['classes']};assert set(reported)==set(classes)
 for t,c in classes.items():
  r=reported[t];source=probability(packet['params'],split(t,packet['params']['lengths']))
  assert Q(r['source'])==source and Q(r['discovered_key_mass'])==c['mass'] and Q(r['weight'])==c['mass']*source and r['hits']==c['hits'] and r['witnesses']==c['count']
 assert result['all_witnesses_independently_replayed']==len(unique)

def replay_science(rows,plants,nulls):
 """Re-aggregate sealed integer streams and independently recompute all summaries."""
 oracle=history();from source_probability import probability
 for row in rows:
  tag=row['tag'];packet=read(f'generated/solver/{tag}.input.json');result=read(f'generated/solver/{tag}.output.json');validate_discovery(packet,result)
  stream=ROOT/f'generated/posterior/{tag}.tsv';fresh=read_stream(stream,packet['params'],packet['ciphertext'],probability,oracle.vector_scorer(packet['params']))
  if tag in nulls:
   assert fresh['counts']==row['census']['complete_keys'] and row['no_key']==(fresh['counts']==0) and row['aggregation_empty']==(not fresh['post']);continue
  assert all(compare(fresh,read(f'generated/posterior/compare{tag}.json')).values())
  assert all(compare_pinned_classes(fresh,ROOT/f'generated/posterior/compare{tag}.tsv',packet['params'],probability).values())
  stored=read(f'generated/posterior/{tag}.independent.json')
  assert stored['weights']=={''.join(map(str,k)):str(v) for k,v in sorted(fresh['post'].items())}
  assert stored['key_masses']=={''.join(map(str,k)):str(v) for k,v in sorted(fresh['masses'].items())}
  assert Q(stored['z'])==fresh['z'] and Q(stored['ball'])==fresh['ball'] and Q(stored['upper'])==fresh['upper']
  full=fresh['post'];d={tuple(v['plaintext']):Q(v['weight']) for v in result['classes'] if Q(v['weight'])>0};z=sum(d.values(),Q());d={k:v/z for k,v in d.items()} if z else {}
  tv=sum((abs(full.get(t,Q())-d.get(t,Q())) for t in set(full)|set(d)),Q())/2
  true=tuple(row['true_class']);ret=tuple(row['returned_class']) if row['returned_class'] is not None else None
  assert Q(row['tv'])==tv and Q(row['planted_posterior'])==full.get(true,Q()) and Q(row['returned_posterior'])==full.get(ret,Q())
  assert row['all_class_support_equal']==(set(fresh['masses'])=={tuple(x['plaintext']) for x in result['classes']}) and row['positive_support_equal']==(set(full)==set(d))
  ball=sum((v for t,v in full.items() if ret is not None and align([ret],[t],3)['distance']<=9),Q())
  assert Q(row['selected_ball'])==ball and Q(row['map_posterior'])==fresh['map_mass'] and row['map_class']==list(fresh['map'])
  assert row['oracle_attainable']==(fresh['ball']>=Q(49,50))
  assert row['miss_label']==(None if row['success'] else ('information' if ret is not None and full.get(ret,Q())>=full[true] else 'search'))
