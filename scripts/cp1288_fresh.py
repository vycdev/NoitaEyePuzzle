"""Frozen supplied-text/names W(6), W(8) pilots and widest-width cohort."""
from cp1288_puzzle import *
from cp1288_jobs import batch
from cp1288_exact import SupportWords

def full_solve(p,output):
 from cp1288_soft import relax
 import numpy as np
 probs,meta=relax(p,min(120.,p['cap']/5),seed=1254);wp=str(output)+'.warm.npy';np.save(wp,probs)
 out=SupportWords(dict(p,candidate_supports={str(j):list(range(83))for j in range(1,27)},diagnostic_marginals=wp),output).run()
 out['warm']=meta;write(output,out);return out

def corpus_for(lang,role):
 books=[b for b in read(R/'SOURCES.json')['books']if b['language']==lang and b['role']==('pilot'if role.startswith('width')else'cohort')]
 index=0 if role=='width6'else 1 if role=='width8'else int(role[-1])
 b=books[index];bp=ROOT/b['body']['path'];assert pin(bp)==b['body'];ps=[]
 for para in read(bp):
  s=unicodedata.normalize('NFKD',para.lower()).encode('ascii','ignore').decode();s=re.sub('[^a-z]+',' ',s).strip()
  if len(s)>=140:ps.append(s)
 assert ps;return [(b['id'],ps)]

def make_cases(name,s,count=2):
 clock('make_'+name);model.corpus=corpus_for;cases=[]
 langs=['EN','FI']if count==2 else ['EN','EN','FI','FI']
 for i,lang in enumerate(langs):
  seed=1288000100000+s*100+(i if count==2 else 1000+i)
  role=name if count==2 else'cohort'+str(i%2)
  p,a=model.plant(lang,seed,role=role,kind='S3',support=s)
  p.update(crib=a['plaintext'],fixed_q=a['q'],fixed_actions={'0':a['T'][0]},support=s,cap=600,growth_warm=True)
  tag=name+f'_plant{i}_{lang}';ip=G/'inputs'/(tag+'.json');ap=G/'answers'/(tag+'.json');write(ip,p);write(ap,a)
  cases.append(dict(tag=tag,type='plant',language=lang,s=s,seed=seed,input=pin(ip),answer=pin(ap)))
  if count==2 or i in (0,2):
   rng=random.Random(seed+100000);text=[row[:]for row in p['crib']]
   for row in text:rng.shuffle(row)
   tag2=tag+'_shuffle';ip2=G/'inputs'/(tag2+'.json');write(ip2,dict(p,crib=text,copies=[]))
   cases.append(dict(tag=tag2,type='null',language=lang,s=s,input=pin(ip2)))
 dump('INPUTS_'+name,dict(utc=utc(),before_calls=True,procedural_sealing_not_OS_blinding=True,cases=cases));return cases

def run_grade(name,s,cases,entry,deadline):
 rows=batch([(c['tag'],read(ROOT/c['input']['path']))for c in cases],entry=entry,deadline=deadline)
 dump('SEAL_'+name,dict(utc=utc(),before_grading=True,outputs=[r.get('output')for r in rows],rows=rows))
 bytag={r['tag']:r for r in rows};graded=[]
 for c in cases:
  row=bytag[c['tag']];p=read(ROOT/c['input']['path']);out=read(ROOT/row['output']['path'])if row.get('output')else dict(keys=[])
  for key in out['keys']:verify(p,key)
  if c['type']=='plant':
   answer=read(ROOT/c['answer']['path'])
   for key in out['keys']:assert key['plaintext']==answer['plaintext']
  graded.append(dict(tag=c['tag'],type=c['type'],certified=row['certified'],status=row['status'],seconds=row['seconds'],rounds=len(out.get('rounds',[]))))
 plants=[r for r in graded if r['type']=='plant'];nulls=[r for r in graded if r['type']=='null']
 count=sum(r['certified']for r in plants);legal=sum(r['certified']for r in nulls)
 passed=count>=(2 if len(plants)==2 else 3)and legal==0 and all(r['status']in ('UNSAT','CAPPED')for r in nulls)
 result=dict(s=s,plants=len(plants),certified=count,nulls=len(nulls),null_legal=legal,passed=passed,rows=graded)
 dump('GRADE_'+name,result);return result

def main():
 clock('stage3_begin');started=time.monotonic();deadline=started+3600
 curve=read(R/'CURVE.json');assert curve['skip_growth']or read(R/'GROWTH.json')['passed']
 dump('STAGE3_START',dict(utc=utc(),monotonic=started,stage_cap=3600))
 subprocess.run([PY,'-B','scripts/cp1288_sources.py'],check=True)
 subprocess.run([PY,'-B','scripts/cp1288_source_audit.py'],check=True)
 assert read(R/'SOURCE_ALIAS_AUDIT.json')['status']=='PASS'
 method='full'if curve['skip_growth']else'growth';entry='cp1288_full_entry.py'if method=='full'else'cp1288_growth.py'
 dump('FRESH_FREEZE',dict(utc=utc(),before_plants=True,method=method,method_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),code=[pin(p)for p in sorted((ROOT/'scripts').glob('cp1288_*.py'))],source=pin(R/'SOURCES.json'),alias_audit=pin(R/'SOURCE_ALIAS_AUDIT.json'),warm='Pinned1261/1265 width-projected warm relaxation,120s,seed1254,max240iterations',law='W(s),k26,whole1027characters and all83 names supplied; exactlys moved cards for each nonzero letter; T0 identity',budget='600s inclusive per call,120s warm included;3600s stage;two single-thread workers; inherited8s exact reserve and4GiB own-RSS cap',success='Both EN/FI plants and no legal keys in2shuffled-text nulls; then W8. Widest passing cohort>=3/4plants and0/2legal nullkeys if time remains.',seeds='1288000100000+s*100+i pilot; +1000+i cohort;null shuffle seed=plantseed+100000',sources='Distinct reserved pilot works for W6/W8; four separate reserved cohort works. A27-folded copy-projected prose. Outputs sealed before answer grading, procedural not OS blinding.'))
 checkpoint('Freeze pool method and unused alias-checked public works before fresh plants')
 dump('FROZEN_COMMIT',dict(commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),utc=utc()))
 results=[];highest=None
 for s in (6,8):
  clock('stage3_width'+str(s));name='width'+str(s);cases=make_cases(name,s)
  result=run_grade(name,s,cases,entry,deadline);results.append(result)
  if result['passed']:highest=s
  dump('FRESH',dict(utc=utc(),rows=results,highest=highest,stage_seconds=time.monotonic()-started))
  checkpoint('Stage3 W'+str(s)+' fresh outputs sealed and graded')
  if not result['passed']:break
 if highest is not None and deadline-time.monotonic()>=600:
  name='cohort'+str(highest);cases=make_cases(name,highest,4);result=run_grade(name,highest,cases,entry,deadline);results.append(dict(result,cohort=True))
 dump('FRESH',dict(utc=utc(),rows=results,highest=highest,stage_seconds=time.monotonic()-started,elapsed=clock('stage3_complete')))
 checkpoint('Stage3 fresh width ladder and available cohort complete')
if __name__=='__main__':main()
