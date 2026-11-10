"""Frozen fresh TCROUND pilots, sealing, anatomy and conditional ladder."""
from rd1256_solver import *
# Reuse only the pinned diagnostic definitions, with this task's globals.
_tree=ast.parse((ROOT/'scripts/rx1254_pilot.py').read_text());exec(compile(ast.Module(body=[x for x in _tree.body if isinstance(x,ast.FunctionDef) and x.name in ('queried','accuracy')],type_ignores=[]),'pinned1254diagnostics','exec'),globals())

def freeze():
 clock('stage2_freeze');assert read(R/'CONTROLS1256.json')['status']=='PASS'
 code=[pin(ROOT/p) for p in ('scripts/rd1256_common.py','scripts/rd1256_puzzle.py','scripts/rd1256_soft.py','scripts/rd1256_solver.py','scripts/rd1256_campaign.py')]
 dump('FREEZE1256',dict(utc=utc(),before_stage2_plants=True,code=code,unknown_order=ORDER,family='1249TC/K0, emit then cyclic advance then legal identity/3cycle/two swaps, T0=id, original reader exclusions',converter=dict(top_r=RANK,beam_width=BEAM,real_offdiagonal_row_mass=MASS,max_pool_rows=MAX_ROWS,minimum_completion_pool=MIN_ROWS,completion='Strongest remaining row maxima pad partial evidence to8; include strongest targets; all scores sum logs across every row; restricted support heuristic only.',assumptions=MAX_ASSUMPTIONS,identity_assumptions=0,release='Lowest confidence/margin row in current UNSAT core, no permanent row exclusions'),soft=dict(seconds=120,seed=1254,iterations=240,identical_function_source='scripts/rx1254_soft.py'),budget=dict(inclusive_call=600,workers=1,threads=1,closeout_reserve=900),seeds=dict(pilot16=1256000004000,pilot20=1256000005000,pilot26=1256000006000,cohort=1256000007000,T=1256000008000,L100=1256000009000,shuffle=1256000004500),stage2_success='Both exact legal plant keys; moved-row top1>=.90 plants and<=.10 shuffled controls, measured on identical planted-path queried moved rows. 0/2 closes;1/2 permits k20only;2/2 with signal failure closes.',ladder='k20,k26 two plants each,stop first0/2;highest2/2 fresh2EN2FI+2 matched1249nulls.>=3/4exact supplied texts and0legalnulls passes. CAPPED isUNKNOWN; no key found in a null is reported with status, not mathematical rejection.',T='Only ifk26cohort passes: two fulltext/nameunknown exact1245T calls,then twoL100if time; all26movesunknown; no soft pass without names or fulltext.',synthetic_only=True,no_eye=True,procedural_not_OS_blinding=True))
 checkpoint('Freeze converter beam and moved-row success rule before fresh pilots')

def ensure_freeze():
 for x in read(R/'FREEZE1256.json')['code']:assert pin(ROOT/x['path'])==x

def make_cases(name,k,seed,count=2,controls=False,nulls=False,rung='K'):
 clock('prepare_'+name);ensure_freeze();cases=[];packets=[]
 langs=['EN','FI'] if count==2 else ['EN','EN','FI','FI']
 for i,lang in enumerate(langs):
  tag=f'{name}_plant{i}_{lang}';p,a=plant(lang,seed+i,k,600,rung);ip=G/'inputs'/(tag+'.json');ap=G/'answers'/(tag+'.json');assert not ip.exists();write(ip,p);write(ap,a);packets.append(p);cases.append(dict(tag=tag,type='plant',language=lang,k=k,seed=seed+i,rung=rung,input=pin(ip),answer=pin(ap)))
  if controls:
   ct=[r[:] for r in p['crib']];rng=random.Random(1256000004500+i)
   for row in ct:rng.shuffle(row)
   control=dict(p,crib=ct,copies=[]);tag2=tag+'_shuffle';ip2=G/'inputs'/(tag2+'.json');write(ip2,control);assert all(collections.Counter(x)==collections.Counter(y) for x,y in zip(ct,p['crib']));cases.append(dict(tag=tag2,type='shuffle',language=lang,k=k,seed=1256000004500+i,rung=rung,input=pin(ip2),reference=pin(ip),answer=pin(ap)))
 if nulls:
  for i,index in enumerate((0,2)):
   tag=f'{name}_null{i}';p,cert=model.matched_null(packets[index],seed+100+i);ip=G/'inputs'/(tag+'.json');cp=G/'inputs'/(tag+'.certificate.json');write(ip,p);write(cp,cert);cases.append(dict(tag=tag,type='null',k=k,seed=seed+100+i,rung=rung,input=pin(ip),certificate=pin(cp)))
 dump('INPUTS_'+name,dict(utc=utc(),k=k,cases=cases,before_solver_calls=True));return cases

def run_cases(name,cases):
 rows=[]
 for c in cases:
  p=read(ROOT/c['input']['path']);assert pin(ROOT/c['input']['path'])==c['input'];out,r=launch(c['tag'],p);rows.append(dict(r,type=c['type'],k=c['k']));dump('CALLS_'+name,dict(utc=utc(),rows=rows))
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

def main():
 clock('stage2_begin');ensure_freeze();done=[];highest=None;restricted=False
 cases=make_cases('pilot16',16,1256000004000,controls=True);rows=run_cases('pilot16',cases);g=grade('pilot16',cases,rows);done.append(dict(stage='pilot16',k=16,certified=g['certified'],plants=2));signal=g['aggregate']['plant']['moved_top1_accuracy']>=.90 and g['aggregate']['shuffle']['moved_top1_accuracy']<=.10
 dump('STAGE2_1256',dict(utc=utc(),certified=g['certified'],signal_pass=signal,stop=g['certified']==0 or (g['certified']==2 and not signal)))
 if g['certified']<2 or not signal:anatomy('pilot16',g)
 clock('stage2_complete');checkpoint('Stage2 fresh k16 pilots sealed and graded')
 if g['certified']==0 or (g['certified']==2 and not signal):
  dump('CAMPAIGN1256',dict(utc=utc(),done=done,stop='STAGE2_STOP',highest_pilot_2of2=None,cohort='NOT_ELIGIBLE',T='NOT_ELIGIBLE'));return
 if g['certified']==2:highest=16
 else:restricted=True
 for k in ([20] if restricted else [20,26]):
  clock('stage3_k'+str(k));name='pilot'+str(k);cases=make_cases(name,k,1256000005000 if k==20 else 1256000006000);rows=run_cases(name,cases);g=grade(name,cases,rows);done.append(dict(stage=name,k=k,certified=g['certified'],plants=2))
  if g['certified']==2:highest=k
  else:anatomy(name,g)
  clock('stage3_k'+str(k)+'_complete');checkpoint('Stage3 k'+str(k)+' pilot sealed and graded')
  if g['certified']==0:break
 cohort=None
 if highest:
  name='cohort'+str(highest);cases=make_cases(name,highest,1256000007000+highest*10,count=4,nulls=True);rows=run_cases(name,cases);cohort=grade(name,cases,rows);done.append(dict(stage=name,k=highest,certified=cohort['certified'],plants=4,null_legal=cohort['null_legal']));clock('stage3_cohort_complete');checkpoint('Stage3 highest passing cohort sealed and graded')
 if highest==26 and cohort and cohort['POWERED']:
  for rung,seed in [('T',1256000008000),('L100',1256000009000)]:
   if (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()<2200:break
   clock('stage4_'+rung);name='rung'+rung;cases=make_cases(name,26,seed,rung=rung);rows=run_cases(name,cases);g=grade(name,cases,rows);done.append(dict(stage=name,k=26,certified=g['certified'],plants=2));checkpoint('Stage4 '+rung+' pilot sealed and graded')
 dump('CAMPAIGN1256',dict(utc=utc(),done=done,highest_pilot_2of2=highest,cohort=None if not cohort else dict(certified=cohort['certified'],plants=4,null_legal=cohort['null_legal'],POWERED=cohort['POWERED']),T='CONDITIONAL',stop='COMPLETED_ELIGIBLE_STAGES'))
if __name__=='__main__':
 if len(sys.argv)>1 and sys.argv[1]=='freeze':freeze()
 else:main()
