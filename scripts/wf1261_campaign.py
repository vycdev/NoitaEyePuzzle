"""Frozen fresh TCWIDE pilots, sealing, anatomy and conditional ladder."""
from wf1261_solver import *
# Reuse only the pinned diagnostic definitions, with this task's globals.
_tree=ast.parse(subprocess.check_output(['git','show','ccc8810b5:scripts/rx1254_pilot.py'],text=True));exec(compile(ast.Module(body=[x for x in _tree.body if isinstance(x,ast.FunctionDef) and x.name in ('queried','accuracy')],type_ignores=[]),'pinned1254diagnostics','exec'),globals())

def freeze():
 clock('stage2_freeze_before_any_new_plant');assert (R/'DIAGNOSIS1261.json').exists()
 code=[pin(ROOT/f'scripts/wf1261_{v}.py') for v in ('common','baseline','soft','solver','model','fold','sat','puzzle','campaign','controls','diagnose')]
 input_pins=[pin(ROOT/p)for p in ('results/cleanroom_1242_20261110/S3_CONTRACT_REPLAY1242.json','results/coreskel3_1225_20261109/SKELETON1225.json','results/tcwidefix_1261_20261110/SOURCES1261.json','results/tcwidefix_1261_20261110/SOURCE_ALIAS_AUDIT1261.json')]
 dump('FREEZE1261',dict(utc=utc(),before_any_fresh_plant=True,code=code,input_pins=input_pins,law='W(s), k26; independent uniform exact-s derangements; identity T0; inherited reader exclusions. Whole text and names supplied.',one_change='KL project each letter table to expected moved mass s throughout fitting; no unknown support supplied or permanently masked.',unchanged=dict(converter='1259 exact-s chosen-support Murty top8,beam64,128 retractable moved rows',soft='Same counts,prior,damping,temperature,three deterministic restarts,max240iterations,120s',exact='Pinned1259 support-s SAT and physical/pull/decoder replay'),soft=dict(seconds=120,iterations=240,seed=1254,projection_iterations=512,projection_tolerance=1e-7),budget=dict(inclusive_seconds=600,workers=2,threads_per_worker=1),success='At each width, both plants certified by exact replay of every message, aggregate queried moved-row top1>=.90 plants and<=.10 shuffles. No cohort unless some s>=6passes2/2.',ladder='5,6,8; if8passes12then16; stop firstfailure with support/value/conversion anatomy.',cohort='Largestpassing>=6:4freshplants2EN2FI from reserved cohort works+2matchednulls,600s each;seal all outputs before grading;report x/4.',checks='10knownkey1027charactercontrols;3fittedtiny exactsets;s6/s8 fitted small;one old1259s4 supplied-text recovery;2injectedfaults. Stop immediately on failed check; no tuning.',seeds='1261000001000+i known;1261000002000+i tiny;1261000003000+s small;1261000100000+s*100+i pilots;1261000200000+s*100+i cohort;1261000300000+s*100+i shuffle',synthetic_only=True,no_eye=True,no_gate_credit=True,procedural_not_OS_blinding=True))
 checkpoint('Freeze single width-aware fix and checks before fresh plants')

def ensure_freeze():
 frozen=read(R/'FREEZE1261.json')
 for x in frozen['code']+frozen['input_pins']:assert pin(ROOT/x['path'])==x

def make_cases(name,s,seed,count=2,controls=False,nulls=False):
 clock('prepare_'+name);ensure_freeze();cases=[];packets=[];langs=['EN','FI']if count==2 else ['EN','EN','FI','FI']
 for i,lang in enumerate(langs):
  tag=f'{name}_plant{i}_{lang}';p,a=plant(lang,seed+i,s,600,role='pilot'if count==2 else 'cohort');ip=G/'inputs'/(tag+'.json');ap=G/'answers'/(tag+'.json');assert not ip.exists();write(ip,p);write(ap,a);packets.append(p);cases.append(dict(tag=tag,type='plant',language=lang,k=26,support=s,seed=seed+i,rung='K',input=pin(ip),answer=pin(ap)))
  if controls:
   text=[r[:]for r in p['crib']];shseed=1261000300000+s*100+i;rng=random.Random(shseed)
   for row in text:rng.shuffle(row)
   control=dict(p,crib=text,copies=[]);tag2=tag+'_shuffle';ip2=G/'inputs'/(tag2+'.json');write(ip2,control);assert all(collections.Counter(x)==collections.Counter(y)for x,y in zip(text,p['crib']));cases.append(dict(tag=tag2,type='shuffle',language=lang,k=26,support=s,seed=shseed,rung='K',input=pin(ip2),reference=pin(ip),answer=pin(ap)))
 if nulls:
  for i,index in enumerate((0,2)):
   tag=f'{name}_null{i}';p,cert=model.matched_null(packets[index],seed+100+i);ip=G/'inputs'/(tag+'.json');cp=G/'inputs'/(tag+'.certificate.json');write(ip,p);write(cp,cert);cases.append(dict(tag=tag,type='null',k=26,support=s,seed=seed+100+i,rung='K',input=pin(ip),certificate=pin(cp)))
 dump('INPUTS_'+name,dict(utc=utc(),support=s,cases=cases,before_solver_calls=True));return cases

def run_cases(name,cases):
 from wf1261_diagnose import batch
 for c in cases:assert pin(ROOT/c['input']['path'])==c['input']
 done=batch([(c['tag'],read(ROOT/c['input']['path']))for c in cases]);rows=[dict(done[c['tag']],type=c['type'],k=c['k'])for c in cases];dump('CALLS_'+name,dict(utc=utc(),rows=rows))
 seal=[]
 for r in rows:
  x=dict(r);op=ROOT/r['output']['path']
  for suffix,field in (('.marginals.npy','marginals'),('.soft.json','soft'),('.round.json','rounding')):
   path=Path(str(op)+suffix)
   if path.exists():x[field]=pin(path)
  seal.append(x)
 dump('SEAL_'+name,dict(utc=utc(),before_answer_reveal=True,procedural_not_OS_blinding=True,rows=seal));return rows

def grade(name,cases,rows):
 assert (R/('SEAL_'+name+'.json')).exists();scores=[]
 for c,r in zip(cases,rows):
  assert pin(ROOT/r['output']['path'])==r['output'];p=read(ROOT/r['input']['path']);out=read(ROOT/r['output']['path']);keys=out['keys']
  for key in keys:model.verify(p,key)
  d=dict(tag=c['tag'],type=c['type'],k=c['k'],status=out['status'],certified=bool(keys),seconds=r['seconds'],soft_seconds=(out.get('soft') or {}).get('seconds'),conversion_stage=out.get('rounding',{}).get('stage'),correct=None)
  if c['type'] in ('plant','shuffle'):
   a=read(ROOT/c['answer']['path']);assert pin(ROOT/c['answer']['path'])==c['answer']
   if c['type']=='plant' and keys:
    d['correct']=sum(x==y for rr,ss in zip(keys[0]['plaintext'],a['plaintext']) for x,y in zip(rr,ss));
    if c['rung'] in ('K','T'):assert d['correct']==1027,'FULL_K_T_TEXT_REQUIRED'
    d['equivalence_certified_by_exact_reencryption']=True
   if c['rung']=='K':
    ref=read(ROOT/c.get('reference',c['input'])['path']);q=queried(ref,a);mp=Path(str(ROOT/r['output']['path'])+'.marginals.npy')
    if mp.exists():d['accuracy']=accuracy(np.load(mp),a,q)
    rp=Path(str(ROOT/r['output']['path'])+'.round.json')
    if rp.exists():
     rd=read(rp);T=rd['best_T'];per=[]
     for j,qs in sorted(q.items()):
      choices=rd['top_choices'][str(j)];per.append(dict(letter=j,name=ABC[j],uses=sum(rr.count(j) for rr in ref['crib']),queried=len(qs),rows_correct=sum(T[j][s]==a['T'][j][s] for s in qs),query_move_correct=all(T[j][s]==a['T'][j][s] for s in qs),whole_original_move_correct=T[j]==a['T'][j],original_in_top_r=next((i+1 for i,z in enumerate(choices) if z['row']==a['T'][j]),None),equivalent_on_queries_in_top_r=next((i+1 for i,z in enumerate(choices) if all(z['row'][s]==a['T'][j][s] for s in qs)),None)))
     d['anatomy']=dict(initial_replay=rd['initial_replay'],unknown_letters=len(per),query_correct_letters=sum(x['query_move_correct'] for x in per),original_correct_letters=sum(x['whole_original_move_correct'] for x in per),per_letter=per,beam_checks=rd.get('beam_replay_checks',1),beam_exhausted=rd.get('beam_exhausted'),assumptions=out.get('assumptions'))
  scores.append(d)
 aggregate={}
 for label in ('plant','shuffle'):
  ss=[x['accuracy']['counts'] for x in scores if x['type']==label and 'accuracy' in x];tot={k:sum(x[k] for x in ss) for k in ('rows','top1','top5','moved_rows','moved_top1','moved_top5')}
  for k,den in [('top1','rows'),('top5','rows'),('moved_top1','moved_rows'),('moved_top5','moved_rows')]:tot[k+'_accuracy']=tot[k]/max(1,tot[den])
  aggregate[label]=tot
 plants=[x for x in scores if x['type']=='plant'];nulls=[x for x in scores if x['type']=='null'];d=dict(utc=utc(),rows=scores,aggregate=aggregate,certified=sum(x['certified'] for x in plants),plants=len(plants),nulls=len(nulls),null_legal=sum(x['certified'] for x in nulls));d['POWERED']=len(plants)==4 and d['certified']>=3 and len(nulls)==2 and d['null_legal']==0;dump('GRADE_'+name,d);print('GRADE',name,d['certified'],len(plants),aggregate,flush=True);return d

def anatomy(name,grade):
 dump('ANATOMY_'+name,dict(utc=utc(),post_seal_only=True,rows=[{k:x[k] for k in ('tag','status','certified','anatomy') if k in x} for x in grade['rows']],interpretation='Restricted support rounding and bounded beam are heuristics. Missing true queried action among retained alternatives can forceSATfallback; original differences at unqueried sites may be equivalent. CAPPED isUNKNOWN, not model rejection.'))

def bits(s,n=83):
 d0,d1=1,0
 for k in range(2,s+1):d0,d1=d1,(k-1)*(d1+d0)
 one=math.log2(math.comb(n,s)*d1)
 return dict(support=s,bits_per_move=one,unknown_moves=26,key_bits=26*one,text_bits=6550,ratio=26*one/6550,scope='Unconditioned support-s counting estimate C(83,s)*!s perletter; inherited reader exclusions reduce it. Names and whole text supplied, q not counted.')
def main():
 clock('stage3_begin');ensure_freeze();assert read(R/'CONTROLS1261.json')['status']=='PASS';done=[];highest=None
 for width in (5,6,8,12,16):
  clock('stage3_width_'+str(width));name='width'+str(width);cases=make_cases(name,width,1261000100000+width*100,controls=True);rows=run_cases(name,cases);g=grade(name,cases,rows);passed=g['certified']==2 and g['aggregate']['plant']['moved_top1_accuracy']>=.90 and g['aggregate']['shuffle']['moved_top1_accuracy']<=.10
  row=dict(support=width,passed=passed,certified=g['certified'],plants=2,plant_moved_top1=g['aggregate']['plant']['moved_top1_accuracy'],shuffle_moved_top1=g['aggregate']['shuffle']['moved_top1_accuracy'],counting=bits(width));done.append(row)
  if passed:highest=width
  else:anatomy(name,g)
  dump('LADDER1261',dict(utc=utc(),rows=done,highest_passing=highest));clock('stage3_width_'+str(width)+'_complete');checkpoint('Width '+str(width)+' sealed plants and shuffle controls graded')
  if not passed:break
 cohort=None
 if highest is not None and highest>=6:
  clock('stage4_cohort');name='cohort'+str(highest);cases=make_cases(name,highest,1261000200000+highest*100,count=4,nulls=True);rows=run_cases(name,cases);g=grade(name,cases,rows);cohort=dict(support=highest,certified=g['certified'],plants=4,nulls=2,null_legal=g['null_legal']);dump('COHORT1261',cohort);checkpoint('Largest passing width fresh sealed cohort graded')
 dump('FINAL1261',dict(utc=utc(),done=done,largest_passing=highest,cohort=cohort,stop='FIRST_FAILURE_OR_LADDER_END',elapsed=clock('campaign_complete'),readable_eye=False))
if __name__=='__main__':
 if len(sys.argv)>1 and sys.argv[1]=='freeze':freeze()
 else:main()
