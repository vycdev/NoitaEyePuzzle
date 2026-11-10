"""Frozen names-unknown pilots, procedural sealing and post-seal grading."""
from nm1260_solver import *
defs('scripts/rx1254_pilot.py',{'queried','accuracy'},globals())

def freeze():
 clock('stage2_freeze');assert read(R/'CONTROLS1260.json')['status']=='PASS'
 files=['scripts/nm1260_'+s+'.py' for s in ('common','puzzle','inherited','soft','convert','solver','partial','campaign')]
 dump('FREEZE1260',dict(utc=utc(),code=[pin(ROOT/p) for p in files],before_stage2_plants=True,law='Pinned1249 TC/K0, emit, cyclic advance, identity/3cycle/two swaps; T0=id; unchanged reader exclusions and unknown order',names='83x83 Sinkhorn reset name table; identity-unknown weighted bootstrap exp(-4m/83), exact known-prefix anchors, 3 deterministic restarts, alternating name/move projected updates, Hungarian name conversion',soft_seconds=240,soft_iterations=480,call_seconds=600,threads=1,converter='Pinned1256 legal round/64move beam;16low-margin edge-exclusion naming alternatives;<=128movedrows+83names retractable1245assumptions, lowest confidence core release; exact legal all-nine-body replay only',seeds=dict(pilot8=1260000004000,pilot26=1260000005001,pilot16=1260000006000,cohort=1260000007000,L100=1260000008000,shuffle=1260000004500),success='Both plants certify, each plant naming marginal top1>=90%, each control naming marginal top1<=its own bootstrap; stop first0/2. k26failure with k8pass allows one k16bisection. k26pass ->4plants2matched1249nulls,>=3/4plants and no legal null keys required. Only then L100 if time.',grading='All83glyphs, marginaltop1 and Hungarian naming; moved rows use identical planted-path masks for plants/shuffles; positionbins0,1:10,10:30,30:60,60:100,100:end',synthetic_only=True,no_eye=True,procedural_not_OS_blinding=True))
 checkpoint('Freeze joint names and moves solver before Stage2 plants')

def ensure_freeze():
 for x in read(R/'FREEZE1260.json')['code']:assert pin(ROOT/x['path'])==x

def make_cases(name,k,seed,count=2,controls=True,nulls=False):
 clock('prepare_'+name);ensure_freeze();cases=[];packets=[];langs=['EN','FI'] if count==2 else ['EN','EN','FI','FI'];role='pilot' if count==2 else 'cohort'
 for i,lang in enumerate(langs):
  tag=f'{name}_plant{i}_{lang}';p,ans=plant(lang,seed+i,k,600,'T',role);write(G/'inputs'/(tag+'.json'),p);write(G/'answers'/(tag+'.json'),ans);packets.append(p);c=dict(tag=tag,type='plant',language=lang,k=k,seed=seed+i,role=role,input=pin(G/'inputs'/(tag+'.json')),answer=pin(G/'answers'/(tag+'.json')));cases.append(c)
  if controls:
   rng=random.Random(1260000004500+k*10+i);text=[r[:] for r in p['crib']]
   for rr in text:rng.shuffle(rr)
   tag2=tag+'_shuffle';pp=dict(p,crib=text,copies=[]);write(G/'inputs'/(tag2+'.json'),pp);cases.append(dict(c,tag=tag2,type='shuffle',seed=1260000004500+k*10+i,input=pin(G/'inputs'/(tag2+'.json')),reference=c['input']))
 if nulls:
  for i,idx in enumerate((0,2)):
   tag=f'{name}_null{i}';p,cert=model.matched_null(packets[idx],seed+100+i);write(G/'inputs'/(tag+'.json'),p);write(G/'inputs'/(tag+'.certificate.json'),cert);cases.append(dict(tag=tag,type='null',k=k,seed=seed+100+i,input=pin(G/'inputs'/(tag+'.json')),certificate=pin(G/'inputs'/(tag+'.certificate.json'))))
 dump('INPUTS_'+name,dict(utc=utc(),cases=cases,before_calls=True));return cases

def run_cases(name,cases):
 rows=[]
 for c in cases:
  if (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()<=1500:
   dump('INCOMPLETE_'+name,dict(utc=utc(),blocker='HARD_TIME_LIMIT: cannot fit600s call plus900s closeout reserve',completed=len(rows),planned=len(cases)));break
  p=read(ROOT/c['input']['path']);o,r=launch(c['tag'],p,'partial' if c.get('rung')=='L100' else 'solve');rows.append(dict(r,type=c['type'],k=c['k']));dump('CALLS_'+name,dict(rows=rows))
 seal=[]
 for r in rows:
  d=dict(r)
  for suf,label in (('.marginals.npy','marginals'),('.names.npy','names'),('.soft.json','soft'),('.round.json','rounding')):
   p=Path(str(ROOT/r['output']['path'])+suf)
   if p.exists():d[label]=pin(p)
  seal.append(d)
 dump('SEAL_'+name,dict(utc=utc(),before_answer_reveal=True,procedural_not_OS_blinding=True,rows=seal));return rows

def grade(name,cases,rows):
 assert (R/('SEAL_'+name+'.json')).exists();scores=[]
 for c,r in zip(cases,rows):
  p=read(ROOT/c['input']['path']);o=read(ROOT/r['output']['path']);d=dict(tag=c['tag'],type=c['type'],k=c['k'],seconds=r['seconds'],status=o['status'],certified=bool(o['keys']))
  for key in o['keys']:model.verify(p,key)
  if c['type'] in ('plant','shuffle'):
   ans=read(ROOT/c['answer']['path']);ref=read(ROOT/c.get('reference',c['input'])['path']);Q=np.load(str(ROOT/r['output']['path'])+'.names.npy');P=np.load(str(ROOT/r['output']['path'])+'.marginals.npy');boot,bm,_=bootstrap(p);qq=np.argmax(Q,axis=1);bq=np.argmax(boot,axis=1);true=np.asarray(ans['q']);d['naming']=dict(glyphs=len(Q),top1=int((qq==true).sum()),hungarian=int((np.asarray(hard(Q))==true).sum()),bootstrap_top1=int((bq==true).sum()),bootstrap_hungarian=int((np.asarray(hard(boot))==true).sum()));d['moves']=accuracy(P,ans,queried(dict(ref,crib=ans['plaintext']),ans))
   bins=[]
   for lo,hi in ((0,1),(1,10),(10,30),(30,60),(60,100),(100,10000)):
    obs=[y for rr in ref['ciphertext'] for y in rr[lo:hi]];bins.append(dict(start=lo,end=hi,observations=len(obs),naming_top1=sum(int(qq[y]==true[y]) for y in obs),bootstrap_top1=sum(int(bq[y]==true[y]) for y in obs)))
   d['position_bins']=bins
   rd=o.get('rounding',{});selected=rd.get('best_T');pathbins=[dict(start=lo,end=hi,observations=0,correct=0) for lo,hi in ((0,1),(1,10),(10,30),(30,60),(60,100),(100,10000))]
   if selected:
    for text,ct in zip(ans['plaintext'],ref['ciphertext']):
     deck=list(range(len(Q)))
     for t,(x,y) in enumerate(zip(text,ct)):
      box=next(z for z in pathbins if z['start']<=t<z['end']);box['observations']+=1;box['correct']+=int(deck[model.banks(len(Q),len(selected))[x]]==ans['q'][y]);deck=[deck[(v+1)%len(Q)] for v in selected[x]]
   d['selected_move_path_by_position']=pathbins
   qs=queried(dict(ref,crib=ans['plaintext']),ans);choices=rd.get('top_choices',{});retained=sum(any(all(z['row'][s]==ans['T'][j][s] for s in sites) for z in choices.get(str(j),[])) for j,sites in qs.items());bestcompat=sum(bool(selected) and all(selected[j][s]==ans['T'][j][s] for s in sites) for j,sites in qs.items());d['conversion_anatomy']=dict(unknown_letters=len(qs),unqueried_letters=sum(not s for s in qs.values()),queried_compatible_retained_letters=retained,best_queried_compatible_letters=bestcompat,initial_replay=rd.get('initial_replay'),beam_checks=rd.get('replay_checks'))
   nr=d['naming']['top1']/len(Q);mc=d['moves']['counts'];mr=mc['moved_top1']/max(1,mc['moved_rows']);d['failure_components']=[] if d['certified'] else ([name for name,failed in [('bootstrap',d['naming']['bootstrap_top1']/len(Q)<.9),('naming_EM',nr<.9),('move_tables',mr<.9),('legal_conversion_or_completion',nr>=.9 and mr>=.9)] if failed])
   if c['type']=='plant' and o['keys']:
    d['exact_characters']=sum(u==v for rr,ss in zip(o['keys'][0]['plaintext'],ans['plaintext']) for u,v in zip(rr,ss))
    if c.get('rung')!='L100':assert d['exact_characters']==1027
   if o['keys']:d['certified_key_naming_correct']=sum(int(u==v) for u,v in zip(o['keys'][0]['q'],ans['q']))
   d['conversion_stage']=o.get('rounding',{}).get('stage');d['soft_iterations']=o.get('soft',{}).get('iterations');d['released_assumptions']=len(o.get('assumptions',{}).get('released',[]))
  scores.append(d)
 agg={}
 for label in ('plant','shuffle'):
  ss=[x for x in scores if x['type']==label];d={z:sum(x['naming'][z] for x in ss) for z in ('glyphs','top1','hungarian','bootstrap_top1','bootstrap_hungarian')};d.update({z:sum(x['moves']['counts'][z] for x in ss) for z in ('moved_rows','moved_top1','moved_top5')});agg[label]=d
 plants=[x for x in scores if x['type']=='plant'];nulls=[x for x in scores if x['type']=='null'];passed=len(scores)==len(cases) and bool(plants) and all(x['certified'] and x['naming']['top1']/x['naming']['glyphs']>=.9 for x in plants) and all(x['naming']['top1']<=x['naming']['bootstrap_top1'] for x in scores if x['type']=='shuffle');g=dict(utc=utc(),rows=scores,aggregate=agg,certified=sum(x['certified'] for x in plants),plants=len(plants),null_legal=sum(x['certified'] for x in nulls),nulls=len(nulls),pilot_pass=passed);g['cohort_pass']=len(plants)==4 and g['certified']>=3 and len(nulls)==2 and g['null_legal']==0;dump('GRADE_'+name,g);print('GRADE',name,g['certified'],len(plants),'pass',passed,agg,flush=True);return g

def main():
 ensure_freeze();clock('stage2_begin');done=[];highest=None
 for k in (8,26):
  name='pilot'+str(k);cases=make_cases(name,k,1260000004000 if k==8 else 1260000005001);rows=run_cases(name,cases);g=grade(name,cases,rows);done.append(dict(stage=name,k=k,certified=g['certified'],pass_rule=g['pilot_pass']));checkpoint('Stage2 '+name+' sealed and graded')
  if g['pilot_pass']:highest=k
  if not g['pilot_pass']:
   if k==26 and highest==8:
    cases=make_cases('pilot16',16,1260000006000);rows=run_cases('pilot16',cases);g16=grade('pilot16',cases,rows);done.append(dict(stage='pilot16',k=16,certified=g16['certified'],pass_rule=g16['pilot_pass']));highest=16 if g16['pilot_pass'] else 8;checkpoint('Stage3 one k16 bisection sealed and graded')
   dump('CAMPAIGN1260',dict(done=done,highest_passing_k=highest,cohort='NOT_ELIGIBLE',L100='NOT_ELIGIBLE',stop='PILOT_STOP'));return
 if highest==26:
  cases=make_cases('cohort26',26,1260000007000,count=4,controls=False,nulls=True);rows=run_cases('cohort26',cases);g=grade('cohort26',cases,rows);done.append(dict(stage='cohort26',k=26,certified=g['certified'],pass_rule=g['cohort_pass']));checkpoint('Stage3 k26 cohort sealed and graded')
  partial='NOT_ELIGIBLE'
  if g['cohort_pass']:
   if (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()>1500:
    clock('stage4_L100');ensure_freeze();tag='L100_plant0_EN';p,ans=plant('EN',1260000008000,26,600,'L100','pilot');write(G/'inputs'/(tag+'.json'),p);write(G/'answers'/(tag+'.json'),ans);cases=[dict(tag=tag,type='plant',language='EN',k=26,seed=1260000008000,role='pilot',rung='L100',input=pin(G/'inputs'/(tag+'.json')),answer=pin(G/'answers'/(tag+'.json')))];dump('INPUTS_L100',dict(utc=utc(),cases=cases,before_calls=True));rows=run_cases('L100',cases);pg=grade('L100',cases,rows);done.append(dict(stage='L100',k=26,certified=pg['certified'],pass_rule=False));partial=dict(certified=pg['certified'],plants=1,known_letters=sum(v is not None for rr in p['crib'] for v in rr),correct_characters=[x.get('exact_characters') for x in pg['rows']]);checkpoint('Stage4 L100 conditional pilot sealed and graded')
   else:partial='TIME_LIMIT: insufficient600s call plus900s closeout reserve'
  dump('CAMPAIGN1260',dict(done=done,highest_passing_k=highest,cohort=dict(certified=g['certified'],null_legal=g['null_legal'],passed=g['cohort_pass']),L100=partial,stop='COHORT_COMPLETE'))

if __name__=='__main__':
 if len(sys.argv)>1 and sys.argv[1]=='freeze':freeze()
 else:main()
