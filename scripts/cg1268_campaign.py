"""Frozen fresh width ladder, controlled support perturbations and final cohort."""
from cg1268_pipeline import *
from cg1268_diagnose import batch
from cg1268_puzzle import plant
from cg1268_legality import allowed_for
model=core.model

_tree=ast.parse(subprocess.check_output(['git','show','ccc8810b5:scripts/rx1254_pilot.py'],text=True))
exec(compile(ast.Module(body=[x for x in _tree.body if isinstance(x,ast.FunctionDef)and x.name in ('queried','accuracy')],type_ignores=[]),'pinned1254diagnostics','exec'),globals())

def freeze():
 clock('stage2_freeze');assert read(R/'DIAGNOSIS1268.json')['proceed']
 assert read(R/'SOURCE_ALIAS_AUDIT1268.json')['status']=='PASS'
 pins=[pin(p)for p in sorted((ROOT/'scripts').glob('cg1268_*.py'))if p.stem not in ('cg1268_finish',)]
 input_pins=[pin(ROOT/p)for p in ('results/cleanroom_1242_20261110/S3_CONTRACT_REPLAY1242.json','results/coreskel3_1225_20261109/SKELETON1225.json','results/tccore_1268_20261110/SOURCES1268.json','results/tccore_1268_20261110/SOURCE_ALIAS_AUDIT1268.json')]
 dump('FRESH_FREEZE1268',dict(utc=utc(),before_any_fresh_plant=True,code=pins,input_pins=input_pins,law='W(s), k26: emit, cyclic advance, derangement of exactly s selected cards per nonzero letter; letter0 identity. Whole1027text and card names supplied.',fitter='1265 frozen120s width warm fit,400s total exact-s support EM; only reader-feasible initializer repaired.',backend='Single sparse SAT with explicit membership, exactly-s, bijection, reader legality. Sound all-word arc consistency and full eager residual word channels. No hard warm-value assumptions.',rounding='Unchanged1261 top8/beam64. Early finish only exact physical/pull/decoder replay.',ranked_pools='Original120s warm tables, descending1-diagonal with row tie break. r2,4,8,16, strictly ascending. Values from final400s fit guide SAT phases only.',budgets=dict(inclusive=600,fitter=400,warm=120,remaining_exact_fractions=[.125,.20,.275,.40],last_radius_uses_all_unspent_time=True,exact_reserve_max=8,workers=2,threads_per_worker=1),ladder=[6,8,12],width_rule='2plants EN/FI both certified, aggregate queried moved-row top1>=.90;2whole-text shuffles aggregate<=.10 and UNSAT or capped with no key. Stop first failure.',stress_rule='If both ordinaryW6 plants have zero EM exchanges and zero backend membership exchanges, add1fresh plant per language. Initialize each support with planted support minus2true rows plus2wrong rows, reader-feasible; queried true rows removed first. Original fitted warm tables still rank pools; no planted support supplied to backend. Require both certificates and positive support exchange evidence. This is a controlled oracle-origin corruption of initialization, reported separately from unassisted plants.',cohort='Widest passing>=6,4freshplants2EN2FI and2matched shuffle nulls;>=3/4certified and0/2legal null keys.',seeds='1268000100000+s*100+i ladder;1268000150000+i degraded;1268000200000+s*100+i cohort;1268000300000+s*100+i whole-text shuffles',scope='Synthetic-only supplied-text puzzle solvers; no Eye access, hidden-name work, repeat-contract research, recovery-gate credit or shared-base model. Procedural output sealing, not OS blinding.'))
 checkpoint('Freeze600s ranked-pool width ladder and controlled degradation before fresh plants')

def ensure_freeze():
 f=read(R/'FRESH_FREEZE1268.json')
 for x in f['code']+f['input_pins']:assert pin(ROOT/x['path'])==x,x['path']

def degrade(p,a,seed):
 rng=random.Random(seed);supports={};rows=[];qs=queried(p,a)
 for j in range(1,27):
  true={r for r,v in enumerate(a['T'][j])if r!=v};wrong=[r for r in range(83)if r not in true];priority=sorted(true,key=lambda r:(r not in qs[j],r));allowed,_=allowed_for(83,27,j)
  found=None
  for removed in itertools.combinations(priority,2):
   for _ in range(200):
    entering=rng.sample(wrong,2);pool=sorted((true-set(removed))|set(entering))
    if feasible(pool,allowed):found=(pool,list(removed),entering);break
   if found:break
  assert found is not None
  supports[str(j)]=found[0];rows.append(dict(letter=j,removed_true=found[1],added_wrong=found[2],queried_removed=sum(r in qs[j]for r in found[1])))
 return dict(p,degraded_initial_supports=supports),dict(rows=rows,removed=52,added=52,scope='Controlled corruption only; no planted move values or supports reach exact backend. Backend pools still use unmodified fitted warm ranking.')

def make_cases(name,s,seed,count=2,controls=False,nulls=False,degraded=False):
 clock('prepare_'+name);ensure_freeze();cases=[];packets=[];langs=['EN','FI']if count==2 else ['EN','EN','FI','FI']
 for i,lang in enumerate(langs):
  tag=f'{name}_plant{i}_{lang}';p,a=plant(lang,seed+i,s,600,role='pilot'if count==2 else'cohort')
  if degraded:
   p,cert=degrade(p,a,seed+100+i);write(G/'inputs'/(tag+'.degradation.json'),cert)
  ip=G/'inputs'/(tag+'.json');ap=G/'answers'/(tag+'.json');assert not ip.exists();write(ip,p);write(ap,a);packets.append(p)
  cases.append(dict(tag=tag,type='plant',language=lang,support=s,seed=seed+i,input=pin(ip),answer=pin(ap),degraded=degraded))
  if controls:
   text=[r[:]for r in p['crib']];shseed=1268000300000+s*100+i;rng=random.Random(shseed)
   for row in text:rng.shuffle(row)
   pp=dict(p,crib=text,copies=[]);tag2=tag+'_shuffle';ip2=G/'inputs'/(tag2+'.json');write(ip2,pp)
   cases.append(dict(tag=tag2,type='shuffle',language=lang,support=s,seed=shseed,input=pin(ip2),reference=pin(ip),answer=pin(ap)))
 if nulls:
  for i,index in enumerate((0,2)):
   tag=f'{name}_null{i}';pp,cert=core.model.matched_null(packets[index],seed+100+i);ip=G/'inputs'/(tag+'.json');write(ip,pp);write(G/'inputs'/(tag+'.certificate.json'),cert)
   cases.append(dict(tag=tag,type='null',support=s,seed=seed+100+i,input=pin(ip)))
 dump('INPUTS_'+name,dict(utc=utc(),before_calls=True,cases=cases));return cases

def run_grade(name,cases):
 done=batch([(c['tag'],read(ROOT/c['input']['path']))for c in cases],entry='cg1268_pipeline.py')
 sealed=[]
 for c in cases:
  r=done[c['tag']];op=ROOT/r['output']['path'];x=dict(r)
  for suffix,label in (('.marginals.npy','marginals'),('.warm.npy','warm'),('.soft.json','soft'),('.round.json','rounding')):
   path=Path(str(op)+suffix)
   if path.exists():x[label]=pin(path)
  sealed.append(x)
 dump('SEAL_'+name,dict(utc=utc(),before_answer_reveal=True,procedural_not_OS_blinding=True,rows=sealed))
 rows=[]
 for c in cases:
  r=done[c['tag']];p=read(ROOT/c['input']['path']);op=ROOT/r['output']['path'];assert pin(op)==r['output'];out=read(op)
  for key in out['keys']:core.model.verify(p,key)
  row=dict(tag=c['tag'],type=c['type'],status=out['status'],certified=r['certified']and out['seconds']<=600,seconds=r['seconds'],soft_seconds=out.get('soft',{}).get('seconds'),round_stage=out.get('rounding',{}).get('stage'),support_exchanges=out.get('support_exchange_evidence'),pool_stages=out.get('pool_stages',[]))
  if c['type']in ('plant','shuffle'):
   a=read(ROOT/c['answer']['path']);ref=read(ROOT/c.get('reference',c['input'])['path']);qs=queried(ref,a);zp=Path(str(op)+'.marginals.npy')
   if zp.exists():row['accuracy']=accuracy(np.load(zp),a,qs)
   wp=Path(str(op)+'.warm.npy')
   if c['type']=='plant'and wp.exists():
    warm=np.load(wp);details=[]
    for j in range(1,27):
     rank=sorted(range(83),key=lambda r:(-float(1-warm[j,r,r]),r));true={r for r,v in enumerate(a['T'][j])if r!=v}
     details.append(dict(letter=j,last_true_rank=max(rank.index(r)+1 for r in true),queried_moved=len(true&qs[j]),last_queried_true_rank=max([rank.index(r)+1 for r in true&qs[j]]or[0])))
    row['warm_pool_coverage']=dict(min_every_letter_pool=max(v['last_true_rank']for v in details),min_queried_moved_pool=max(v['last_queried_true_rank']for v in details),per_letter=details)
   if c['type']=='plant'and out['keys']:
    row['correct']=sum(x==y for rr,ss in zip(out['keys'][0]['plaintext'],a['plaintext'])for x,y in zip(rr,ss));assert row['correct']==1027
  rows.append(row)
 aggregate={}
 for typ in ('plant','shuffle'):
  values=[r['accuracy']['counts']for r in rows if r['type']==typ and'accuracy'in r]
  moved=sum(v['moved_rows']for v in values);top1=sum(v['moved_top1']for v in values);aggregate[typ]=dict(moved_rows=moved,moved_top1=top1,accuracy=top1/max(1,moved))
 plants=[r for r in rows if r['type']=='plant'];controls=[r for r in rows if r['type']=='shuffle'];nulls=[r for r in rows if r['type']=='null'];certified=sum(r['certified']for r in plants)
 passed=certified==len(plants)and aggregate['plant']['accuracy']>=.90
 if controls:passed=passed and aggregate['shuffle']['accuracy']<=.10 and all(r['status']in ('UNSAT','CAPPED')and not r['certified']for r in controls)
 g=dict(utc=utc(),rows=rows,aggregate=aggregate,certified=certified,plants=len(plants),nulls=len(nulls),null_legal=sum(r['certified']for r in nulls),passed=passed)
 dump('GRADE_'+name,g);print('GRADE',name,certified,len(plants),aggregate,flush=True);return g

def exchanged(row):
 e=row.get('support_exchanges')or{};return e.get('EM_accepted',0)+e.get('backend_membership_exchanges',0)

def main():
 if len(sys.argv)>1 and sys.argv[1]=='freeze':freeze();return
 clock('stage2_width_ladder_begin');ensure_freeze();ladder=[];highest=None
 for width in (6,8,12):
  clock('stage2_width'+str(width));name='width'+str(width);cases=make_cases(name,width,1268000100000+width*100,controls=True);g=run_grade(name,cases);passed=g['passed'];stress=None
  if width==6 and passed and all(exchanged(r)==0 for r in g['rows']if r['type']=='plant'):
   name2='degraded6';cs=make_cases(name2,6,1268000150000,degraded=True);stress=run_grade(name2,cs)
   stress['exchange_requirement']=all(exchanged(r)>0 for r in stress['rows']if r['type']=='plant');stress['passed']=stress['certified']==2 and stress['exchange_requirement'];dump('DEGRADED1268',stress);passed=passed and stress['passed']
  ladder.append(dict(support=width,passed=bool(passed),ordinary_passed=g['passed'],certified=g['certified'],plants=g['plants'],plant_accuracy=g['aggregate']['plant'],shuffle_accuracy=g['aggregate']['shuffle'],stress_passed=None if stress is None else stress['passed']))
  if passed:highest=width
  dump('LADDER1268',dict(utc=utc(),rows=ladder,highest_passing=highest));checkpoint('Stage2 width'+str(width)+' sealed and graded')
  if not passed:break
 cohort=None
 if highest is not None:
  clock('stage3_cohort_begin');name='cohort'+str(highest);cs=make_cases(name,highest,1268000200000+highest*100,count=4,nulls=True);g=run_grade(name,cs);cohort=dict(support=highest,certified=g['certified'],plants=4,nulls=2,null_legal=g['null_legal'],passed=g['certified']>=3 and g['null_legal']==0);dump('COHORT1268',cohort);checkpoint('Stage3 widest passing width cohort sealed and graded')
 dump('FINAL1268',dict(utc=utc(),elapsed=clock('campaign_complete'),ladder=ladder,highest_passing=highest,cohort=cohort,synthetic_only=True,readable_new_text=False))
if __name__=='__main__':main()
