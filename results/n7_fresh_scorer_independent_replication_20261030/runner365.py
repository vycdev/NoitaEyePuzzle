"""Single-worker sealed synthetic replication controller."""
import os,sys,json,random,time,subprocess,signal,shutil
from pathlib import Path
from fractions import Fraction as Q
from common import ROOT,clock,save,digest,history,canon
from aggregate365 import census,wire,split
from validate365 import check
from physical365 import certificate,encrypt

def read(name):return json.loads((ROOT/name).read_text())
def seal(name,paths):save(name,{'files':{str(p.relative_to(ROOT)):digest(p) for p in paths},'clock':clock(name)})
def verify(name):
 for p,h in read(name)['files'].items():
  if digest(ROOT/p)!=h:raise ValueError('seal mismatch')
def null(packet,tag):
 rng=random.Random(tag);ct=[]
 for row in packet['ciphertext']:
  new=row[:7]
  for _ in row[7:]:
   x=rng.randrange(6);new.append(x+(x>=new[-1]))
  ct.append(new)
 return {'tag':tag,'params':packet['params'],'ciphertext':ct}
def generate(plants,nulls,stage):
 oracle=history();paths=[]
 for tag,ntag in zip(plants,nulls):
  p,ct,answer=oracle.make_case(7,4,tag);packet={'tag':tag,'params':p,'ciphertext':ct};n=null(packet,ntag)
  assert sum(p['lengths'])==468 and oracle.old.tree(n['ciphertext'])==p['prefix']
  for path,value in ((f'generated/solver/{tag}.input.json',packet),(f'generated/solver/{ntag}.input.json',n),(f'generated/evaluator/{tag}.answer.json',answer)):
   save(path,value);paths.append(ROOT/path)
 seal(stage+'_INPUT_SEAL.json',paths)
def replay(plants,nulls):
 oracle=history()
 for tag,ntag in zip(plants,nulls):
  p,ct,a=oracle.make_case(7,4,tag);packet={'tag':tag,'params':p,'ciphertext':ct}
  if json.loads(json.dumps(packet))!=read(f'generated/solver/{tag}.input.json') or json.loads(json.dumps(a))!=read(f'generated/evaluator/{tag}.answer.json') or json.loads(json.dumps(null(packet,ntag)))!=read(f'generated/solver/{ntag}.input.json'):raise ValueError('seed replay')
def worker(tag,seed,whole=180,native=60,command=None):
 clock(str(tag)+'_before');target=ROOT/f'generated/solver/{tag}.output.json'
 if target.exists():raise ValueError('repeated worker')
 cmd=command or [sys.executable,'-B',str(ROOT/'solver365.py'),f'generated/solver/{tag}.input.json',str(tag),'--cap',str(native),'--seed',str(seed)]
 start=time.monotonic();p=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True,text=True,env=os.environ.copy())
 failure=None
 try:
  out,err=p.communicate(timeout=whole)
  if p.returncode:failure='exit'
 except subprocess.TimeoutExpired:
  os.killpg(p.pid,signal.SIGKILL);out,err=p.communicate();failure='timeout'
 elapsed=time.monotonic()-start
 if failure or not target.exists():
  failure=failure or 'missing-output';target.unlink(missing_ok=True)
  save(f'generated/solver/{tag}.output.json',{'tag':tag,'accepted':False,'selected_key':None,'selected_text':None,'classes':[],'failure':failure,'seconds':elapsed})
 else:
  v=json.loads(target.read_text());v['failure']=None;v['controller_seconds']=elapsed;save(f'generated/solver/{tag}.output.json',v)
 return elapsed

def enumerate_case(packet,tag):
 p=packet['params'];q=split(canon(x for row in packet['ciphertext'] for x in row),p['lengths']);base=ROOT/f'generated/posterior/{tag}'
 base.with_suffix('.input').write_text('7\n'+'\n'.join(' '.join(map(str,[len(r),*r])) for r in q)+'\n')
 start=time.monotonic();proc=subprocess.run([str(ROOT/'generated/posterior_enumerator'),str(base.with_suffix('.input')),str(base.with_suffix('.tsv'))],capture_output=True,text=True,check=True,timeout=180);stats=json.loads(proc.stderr)
 if stats['key_combinations_containing_first_label']!=108380160:raise ValueError('incomplete enumeration')
 d=census(base.with_suffix('.tsv'),p,packet['ciphertext'],stats['complete_keys']);save(f'generated/posterior/{tag}.independent.json',wire(d))
 return d,stats,time.monotonic()-start

def assess(tag,isnull):
 packet=read(f'generated/solver/{tag}.input.json');result=read(f'generated/solver/{tag}.output.json');check(packet,result,ROOT/f'generated/solver/{tag}.tsv')
 d,stats,seconds=enumerate_case(packet,tag);sealpath=ROOT/f'generated/posterior/{tag}.independent.json';independent=digest(sealpath)
 from source_probability import probability as reference_probability
 from scorer365 import likelihood
 if any(Q(x['source'])!=reference_probability(packet['params'],split(x['plaintext'],packet['params']['lengths'])) for x in result['classes']):raise ValueError('candidate source disagreement')
 if any(value!=reference_probability(packet['params'],split(text,packet['params']['lengths'])) for text,value in d['sources'].items()):raise ValueError('census source disagreement')
 row={'tag':tag,'accepted':result['accepted'],'failure':result.get('failure'),'seconds':result.get('controller_seconds',result['seconds']),'enum_seconds':seconds,'census':stats,'independent_seal':independent,'complete_classes':len(d['masses']),'positive_classes':len(d['posterior'])}
 if isnull:
  row['zero_keys']=stats['complete_keys']==0;return row
 oracle=history();old=oracle.posterior(packet['params'],packet['ciphertext'],f'compare{tag}',180)
 comparison=census(ROOT/f'generated/posterior/compare{tag}.tsv',packet['params'],packet['ciphertext'],old['physical_census']['complete_keys'])
 checks={'all_class_masses':d['masses']==comparison['masses'],'all_class_sources':d['sources']==comparison['sources'],'posterior':d['posterior']=={tuple(r['plaintext']):Q(r['posterior']) for r in old['normalized_weights']},'keys':d['counts']==old['physical_census']['complete_keys'],'classes':len(d['masses'])==old['complete_plaintext_classes'],'normalizer':d['z']==Q(old['marginal_named_q_probability']),'map':d['map_mass']==Q(old['Bayes_class_exact']),'center':d['center']==tuple(old['selected_center']),'ball':d['ball']==Q(old['ball_lower_exact']),'upper':d['upper']==Q(old['ball_upper_exact'])}
 if not all(checks.values()):raise ValueError('posterior disagreement')
 answer=read(f'generated/evaluator/{tag}.answer.json');ct=packet['ciphertext'];truth=answer['plaintext'];assert encrypt(answer['key'],truth)==ct
 cert=certificate(ct,answer['key'],truth,result['selected_key'],result['selected_text']) if result['accepted'] else None
 accuracy=(468-cert['distance'])/468 if cert else 0
 if cert:save(f'generated/cert/{tag}.json',{'alignment':cert,'planted_key':answer['key'],'planted_text':truth,'returned_key':result['selected_key'],'returned_text':result['selected_text'],'ciphertext':ct})
 discovered={tuple(r['plaintext']):Q(r['weight']) for r in result['classes'] if Q(r['weight'])>0};z=sum(discovered.values(),Q());discovered={k:v/z for k,v in discovered.items()} if z else {}
 tv=sum((abs(d['posterior'].get(t,Q())-discovered.get(t,Q())) for t in set(d['posterior'])|set(discovered)),Q())/2
 trueclass=canon(x for r in truth for x in r);returned=tuple(x for r in result['selected_text'] for x in r) if result['accepted'] else None
 label=None if cert and cert['distance']<=9 else ('information' if returned is not None and d['posterior'].get(returned,Q())>=d['posterior'].get(trueclass,Q()) else 'search')
 row.update({'miss_label':label,'success':bool(cert and cert['distance']<=9),'accuracy':accuracy,'certificate':cert,'checks':checks,'discovered_classes':len(result['classes']),'all_support_equal':set(d['masses'])=={tuple(r['plaintext']) for r in result['classes']},'positive_support_equal':set(discovered)==set(d['posterior']),'tv':str(tv)})
 return row

def report(stage,plants,nulls):
 verify(stage+'_INPUT_SEAL.json');verify(stage+'_OUTPUT_SEAL.json');replay(plants,nulls)
 rows=read('generated/'+stage+'_rows.json');tags=plants+nulls
 if len(rows)!=len(tags) or len({r['tag'] for r in rows})!=len(tags) or set(r['tag'] for r in rows)!=set(tags):raise ValueError('row catalogue')
 for row in rows:
  tag=row['tag'];packet=read(f'generated/solver/{tag}.input.json');result=read(f'generated/solver/{tag}.output.json')
  check(packet,result,ROOT/f'generated/solver/{tag}.tsv')
  if row['accepted']!=result['accepted']:raise ValueError('acceptance mismatch')
  p=ROOT/f'generated/posterior/{tag}.tsv';d=census(p,packet['params'],packet['ciphertext'],row['census']['complete_keys'])
  serialized=wire(d)
  if serialized!=read(f'generated/posterior/{tag}.independent.json') or digest(ROOT/f'generated/posterior/{tag}.independent.json')!=row['independent_seal']:raise ValueError('mass mismatch')
  if tag in nulls:
   if row['zero_keys']!=(row['census']['complete_keys']==0):raise ValueError('false zero-key')
  else:
   answer=read(f'generated/evaluator/{tag}.answer.json')
   cert=certificate(packet['ciphertext'],answer['key'],answer['plaintext'],result['selected_key'],result['selected_text']) if result['accepted'] else None
   if cert!=row['certificate'] or row['success']!=bool(cert and cert['distance']<=9):raise ValueError('certificate mismatch')
   if not all(row['checks'].values()):raise ValueError('posterior checks')
 summary={'plant_success':sum(r['success'] for r in rows if r['tag'] in plants),'plant_total':len(plants),'null_accepted':sum(r['accepted'] for r in rows if r['tag'] in nulls),'null_total':len(nulls),'null_zero_keys':sum(r['zero_keys'] for r in rows if r['tag'] in nulls)}
 save(stage+'_REPORT.json',{'summary':summary,'rows':rows,'seed_replay':True})
 # Empty owned output directory; reconstruct all integer/rational census tables,
 # certificates and report independently from closed inputs and search outputs.
 clean=ROOT/'generated/clean'/stage
 if clean.exists():shutil.rmtree(clean)
 clean.mkdir(parents=True)
 rebuilt=[]
 for row in rows:
  tag=row['tag'];packet=read(f'generated/solver/{tag}.input.json');d=census(ROOT/f'generated/posterior/{tag}.tsv',packet['params'],packet['ciphertext'],row['census']['complete_keys'])
  (clean/f'{tag}.json').write_text(json.dumps(wire(d),sort_keys=True,indent=2)+'\n')
  if json.loads((clean/f'{tag}.json').read_text())!=read(f'generated/posterior/{tag}.independent.json'):raise ValueError('clean census')
  result=read(f'generated/solver/{tag}.output.json')
  rr={'tag':tag,'accepted':result['accepted'],'failure':result.get('failure'),'seconds':result.get('controller_seconds',result['seconds']),'enum_seconds':row['enum_seconds'],'census':row['census'],'independent_seal':digest(ROOT/f'generated/posterior/{tag}.independent.json'),'complete_classes':len(d['masses']),'positive_classes':len(d['posterior'])}
  if tag in nulls:
   rr['zero_keys']=d['counts']==0
  else:
   old=read(f'generated/posterior/compare{tag}.json')
   other=census(ROOT/f'generated/posterior/compare{tag}.tsv',packet['params'],packet['ciphertext'],old['physical_census']['complete_keys'])
   checks={'all_class_masses':d['masses']==other['masses'],'all_class_sources':d['sources']==other['sources'],'posterior':d['posterior']=={tuple(x['plaintext']):Q(x['posterior']) for x in old['normalized_weights']},'keys':d['counts']==old['physical_census']['complete_keys'],'classes':len(d['masses'])==old['complete_plaintext_classes'],'normalizer':d['z']==Q(old['marginal_named_q_probability']),'map':d['map_mass']==Q(old['Bayes_class_exact']),'center':d['center']==tuple(old['selected_center']),'ball':d['ball']==Q(old['ball_lower_exact']),'upper':d['upper']==Q(old['ball_upper_exact'])}
   answer=read(f'generated/evaluator/{tag}.answer.json');cert=certificate(packet['ciphertext'],answer['key'],answer['plaintext'],result['selected_key'],result['selected_text']) if result['accepted'] else None
   discovered={tuple(x['plaintext']):Q(x['weight']) for x in result['classes'] if Q(x['weight'])>0};z=sum(discovered.values(),Q());discovered={k:v/z for k,v in discovered.items()} if z else {}
   tv=sum((abs(d['posterior'].get(t,Q())-discovered.get(t,Q())) for t in set(d['posterior'])|set(discovered)),Q())/2
   trueclass=canon(x for r in answer['plaintext'] for x in r);returned=tuple(x for r in result['selected_text'] for x in r) if result['accepted'] else None
   label=None if cert and cert['distance']<=9 else ('information' if returned is not None and d['posterior'].get(returned,Q())>=d['posterior'].get(trueclass,Q()) else 'search')
   if cert:
    expected={'alignment':cert,'planted_key':answer['key'],'planted_text':answer['plaintext'],'returned_key':result['selected_key'],'returned_text':result['selected_text'],'ciphertext':packet['ciphertext']}
    if read(f'generated/cert/{tag}.json')!=expected:raise ValueError('certificate file')
    (clean/f'{tag}.certificate.json').write_text(json.dumps(expected,sort_keys=True,indent=2)+'\n')
   rr.update({'miss_label':label,'success':bool(cert and cert['distance']<=9),'accuracy':(468-cert['distance'])/468 if cert else 0,'certificate':cert,'checks':checks,'discovered_classes':len(result['classes']),'all_support_equal':set(d['masses'])=={tuple(x['plaintext']) for x in result['classes']},'positive_support_equal':set(discovered)==set(d['posterior']),'tv':str(tv)})
  if rr!=row:raise ValueError('reconstructed row mismatch')
  rebuilt.append(rr)
 (clean/'report.json').write_text(json.dumps({'summary':summary,'rows':rebuilt,'seed_replay':True},sort_keys=True,indent=2)+'\n')
 if json.loads((clean/'report.json').read_text())!=read(stage+'_REPORT.json'):raise ValueError('clean report')
 return summary

def stage(stage,plants,nulls,seeds):
 clock(stage+'_before');generate(plants,nulls,stage);order=[x for pair in zip(plants,nulls) for x in pair]
 durations=[]
 for tag,seed in zip(order,seeds):durations.append(worker(tag,seed))
 paths=[ROOT/f'generated/solver/{tag}.output.json' for tag in order]+[ROOT/f'generated/solver/{tag}.tsv' for tag in order if (ROOT/f'generated/solver/{tag}.tsv').exists()]
 seal(stage+'_OUTPUT_SEAL.json',paths)
 rows=[]
 for tag in order:
  clock(stage+'_'+str(tag)+'_evaluation');rows.append(assess(tag,tag in nulls))
 save('generated/'+stage+'_rows.json',rows)
 summary=report(stage,plants,nulls)
 success=summary['plant_success']>= (1 if len(plants)==1 else 3) and summary['null_accepted']==0 and all(r['failure'] is None for r in rows)
 save(stage+'_DECISION.json',{'pass':success,'summary':summary,'search_seconds':durations,'checkpoint':clock(stage+'_completed')})
 return success
