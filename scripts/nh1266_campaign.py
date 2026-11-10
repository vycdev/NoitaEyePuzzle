"""Frozen TCHORIZON pilot/cohort scheduling, sealing and post-seal grading."""
from nh1266_layered import *
defs('scripts/rx1254_pilot.py',{'queried','accuracy'},globals())
from concurrent.futures import ThreadPoolExecutor

def freeze():
 clock('stage2_freeze');files=sorted((ROOT/'scripts').glob('nh1266_*.py'))
 dump('FREEZE1266',dict(utc=utc(),code=[pin(p) for p in files],before_fresh_plants=True,law='Pinned1249 TC/K0; emit, cyclic advance, identity/3cycle/two swaps; move0identity; original no-double reader exclusion and unknown order',solver='Opening exact depth layers for30s; 1260 soft ordering240s (supplied names120s); legal top8-per-letter beam64 with exact physical name completion at EVERY candidate; resume exact layers to585s; depth1,2,4,8,12,20,32,48,72,104,136; no full-text fold; whole move selectors and observed names retract on unsat cores; no heuristic hard domains.',time_seconds=600,workers=2,threads_per_worker=1,qualification='EN/FI k1/4/8 development; 10 fullkey roundtrips; n6,7,8 exhaustive name/move sets; supplied-name1256k26;2faults',seeds=dict(qualification=1266000010000,pilot8=1266000020000,pilot26=1266000030000,pilot16=1266000040000,cohort26=1266000050000,W5=1266000060000),success='Exact legal all1027 physical,pull and decoder replay. Stop first0/2 plant pilot; k8=2/2,k26<2/2 permits16. k26=2/2 permits4plants2nulls,>=3/4 and0nullkeys permitsW5 two+two. No owner plaintext-recovery gate credit: all practice letters supplied.',top1='Returned exact key, else latest exact layer candidate, else soft table; retain raw soft arrays separately. Same true queried moved-row masks for plants and paired shuffles.',blinding='Procedural only: inputs/answers separate, all batch output/table hashes sealed before grading. No OS isolation claim.',synthetic_only=True))
 checkpoint('Freeze depth-layered exact names and moves before fresh plants')

def ensure_freeze():
 for x in read(R/'FREEZE1266.json')['code']:assert pin(ROOT/x['path'])==x

def make_cases(name,k,seed,count=2,controls=True,nulls=False):
 clock('prepare_'+name);ensure_freeze();cases=[];packets=[];langs=['EN','FI'] if count==2 else ['EN','EN','FI','FI'];role='pilot' if count==2 else 'cohort'
 for i,lang in enumerate(langs):
  tag=f'{name}_plant{i}_{lang}';p,ans=plant(lang,seed+i,k,600,'T',role);write(G/'inputs'/(tag+'.json'),p);write(G/'answers'/(tag+'.json'),ans);packets.append(p);c=dict(tag=tag,type='plant',language=lang,k=k,seed=seed+i,role=role,input=pin(G/'inputs'/(tag+'.json')),answer=pin(G/'answers'/(tag+'.json')));cases.append(c)
  if controls:
   rng=random.Random(seed+10000+i);text=[r[:] for r in p['crib']]
   for rr in text:rng.shuffle(rr)
   tag2=tag+'_shuffle';pp=dict(p,crib=text,copies=[]);write(G/'inputs'/(tag2+'.json'),pp);cases.append(dict(c,tag=tag2,type='shuffle',input=pin(G/'inputs'/(tag2+'.json')),reference=c['input']))
 if nulls:
  for i,idx in enumerate((0,2)):
   tag=f'{name}_null{i}';p,cert=model.matched_null(packets[idx],seed+100+i);write(G/'inputs'/(tag+'.json'),p);write(G/'inputs'/(tag+'.certificate.json'),cert);cases.append(dict(tag=tag,type='null',k=k,input=pin(G/'inputs'/(tag+'.json')),certificate=pin(G/'inputs'/(tag+'.certificate.json'))))
 dump('INPUTS_'+name,dict(utc=utc(),cases=cases,before_calls=True));return cases

def run_cases(name,cases):
 rows=[]
 with ThreadPoolExecutor(max_workers=2) as ex:
  for begin in range(0,len(cases),2):
   clock('batch_'+name+'_'+str(begin));ensure_freeze();pair=cases[begin:begin+2]
   if (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()<1500:
    dump('INCOMPLETE_'+name,dict(blocker='HARD12600s limit: cannot launch600s pair plus900s closeout reserve',completed=len(rows),planned=len(cases)));break
   futures=[ex.submit(launch,c['tag'],read(ROOT/c['input']['path'])) for c in pair]
   for c,f in zip(pair,futures):o,r=f.result();rows.append(dict(r,type=c['type'],k=c['k']))
   dump('CALLS_'+name,dict(rows=rows))
 seal=[]
 for r in rows:
  d=dict(r)
  for suf,label in (('.marginals.npy','marginals'),('.names.npy','names'),('.soft_marginals.npy','soft_marginals'),('.soft_names.npy','soft_names'),('.layers.json','layers'),('.soft.json','soft'),('.round.json','rounding')):
   p=Path(str(ROOT/r['output']['path'])+suf)
   if p.exists():d[label]=pin(p)
  seal.append(d)
 dump('SEAL_'+name,dict(utc=utc(),before_answer_reveal=True,procedural_not_OS_blinding=True,rows=seal));return rows

def grade(name,cases,rows):
 assert (R/('SEAL_'+name+'.json')).exists();scores=[]
 for c,r in zip(cases,rows):
  p=read(ROOT/c['input']['path']);o=read(ROOT/r['output']['path']);d=dict(tag=c['tag'],type=c['type'],k=c['k'],seconds=r['seconds'],status=o['status'],certified=bool(o['keys']),layers=o.get('layers',{}))
  for key in o['keys']:model.verify(p,key)
  if c['type'] in ('plant','shuffle'):
   ans=read(ROOT/c['answer']['path']);ref=read(ROOT/c.get('reference',c['input'])['path']);P=np.load(str(ROOT/r['output']['path'])+'.marginals.npy');Q=np.load(str(ROOT/r['output']['path'])+'.names.npy');qs=queried(dict(ref,crib=ans['plaintext']),ans);d['naming']=dict(glyphs=len(Q),top1=int((Q.argmax(axis=1)==np.asarray(ans['q'])).sum()));d['moves']=accuracy(P,ans,qs)
   for s in ('soft_names','soft_marginals'):
    fp=Path(str(ROOT/r['output']['path'])+'.'+s+'.npy')
    if fp.exists():
     z=np.load(fp)
     d[s]=dict(top1=int((z.argmax(axis=1)==np.asarray(ans['q'])).sum())) if s=='soft_names' else accuracy(z,ans,qs)
   lp=Path(str(ROOT/r['output']['path'])+'.layers.json');anatomy=[]
   if lp.exists():
    for e in read(lp)['layers']:
     z={kk:v for kk,v in e.items() if kk!='model'}
     if e.get('complete'):
      key=e['model'];true=np.asarray(ans['q']);qq=np.asarray(key['q']);glyphs=sorted({y for rr in ref['ciphertext'] for y in rr[:e['depth']]});z.update(names_correct=int((qq==true).sum()),names_observed=len(glyphs),names_observed_correct=sum(qq[y]==true[y] for y in glyphs));z['names_observed_correct']=int(z['names_observed_correct']);z['moves_correct']=accuracy(np.eye(len(Q))[np.asarray(key['T'])],ans,qs)['counts']['moved_top1']
     anatomy.append(z)
   d['layer_anatomy']=anatomy;wrong=[e['depth'] for e in anatomy if e.get('complete') and e['names_observed_correct']<e['names_observed']];d['first_wrong_observed_name_layer']=min(wrong) if wrong else None
   if o['keys']:d['exact_characters']=sum(u==v for rr,ss in zip(o['keys'][0]['plaintext'],ans['plaintext']) for u,v in zip(rr,ss));assert d['exact_characters']==1027
  scores.append(d)
 agg={}
 for label in ('plant','shuffle'):
  ss=[x for x in scores if x['type']==label];agg[label]=dict(glyphs=sum(x['naming']['glyphs'] for x in ss),names_top1=sum(x['naming']['top1'] for x in ss),moved_rows=sum(x['moves']['counts']['moved_rows'] for x in ss),moved_top1=sum(x['moves']['counts']['moved_top1'] for x in ss))
 plants=[x for x in scores if x['type']=='plant'];nulls=[x for x in scores if x['type']=='null'];g=dict(utc=utc(),rows=scores,aggregate=agg,certified=sum(x['certified'] for x in plants),plants=len(plants),nulls=len(nulls),null_legal=sum(x['certified'] for x in nulls));g['pilot_pass']=len(plants)==2 and g['certified']==2;g['cohort_pass']=len(plants)==4 and g['certified']>=3 and len(nulls)==2 and g['null_legal']==0;dump('GRADE_'+name,g);print('GRADE',name,g['certified'],g['plants'],agg,flush=True);return g

def main():
 clock('stage3_pilots');ensure_freeze();done=[];passed8=False;passed26=False
 for k,seed in [(8,1266000020000),(26,1266000030000)]:
  cases=make_cases('pilot'+str(k),k,seed);rows=run_cases('pilot'+str(k),cases);g=grade('pilot'+str(k),cases,rows);done.append(dict(stage='pilot'+str(k),certified=g['certified'],plants=g['plants']));checkpoint('Stage3 pilot'+str(k)+' sealed and graded')
  if k==8:passed8=g['certified']==2
  if k==26:passed26=g['certified']==2
  if g['certified']==0 or len(rows)<len(cases):break
 if passed8 and not passed26 and any(d['stage']=='pilot26' for d in done):
  cases=make_cases('pilot16',16,1266000040000);rows=run_cases('pilot16',cases);g=grade('pilot16',cases,rows);done.append(dict(stage='pilot16',certified=g['certified'],plants=g['plants']));checkpoint('Stage3 k16 bisection sealed and graded')
 cohort='NOT_ELIGIBLE';wide='NOT_ELIGIBLE'
 if passed26:
  clock('stage4_cohort');cases=make_cases('cohort26',26,1266000050000,4,False,True);rows=run_cases('cohort26',cases);g=grade('cohort26',cases,rows);cohort=dict(certified=g['certified'],plants=g['plants'],null_legal=g['null_legal']);done.append(dict(stage='cohort26',certified=g['certified'],plants=g['plants']));checkpoint('Stage4 cohort sealed and graded')
  if g['cohort_pass']:
   from nh1266_width import run_width
   wide=run_width()
 dump('CAMPAIGN1266',dict(done=done,k8_pass=passed8,k26_pass=passed26,cohort=cohort,W5=wide));checkpoint('Campaign stop and eligibility receipts')
if __name__=='__main__':
 if len(sys.argv)>1 and sys.argv[1]=='freeze':freeze()
 else:main()
