"""Budgeted conditional main release panel; caps and90-minute stage preserved."""
from s3c1230_release import *
from s3c1230_jobs import wave

def run_bound_calls(powered,end):
 ids={d['index']for d in powered};ds=[d for d in hosts()if d['index']in ids]
 if (end-dt.datetime.now(dt.timezone.utc)).total_seconds()<615:
  dump('RELEASE_BOUNDS1230',dict(utc=utc(),status='UNRUN_STAGE_TIME_LIMIT',rows=[],reason='Nextfull600sboundbatch+15slaunchcannotfit.'));return
 pins=read(R/'PINS1230.json');dump('BOUND_FREEZE1230',dict(utc=utc(),powered=pin(R/'RELEASE_ROOT_PILOT1230.json'),hosts=ds,Eye=pins['Eye'],parents=pins['parents'],pools=POOLS,solver=pin(ROOT/'scripts/s3c1230_release_bounds.py'),cap_per_batch=600,stage_end=end.isoformat(),positive_unit_seeds=[1230000982000,1230000982999],positive_units='Fresh0/1fulllegalplants perpoweredT1law; everycomputednecessarylower mustnotexceedits independentlyreplayedlegal plantedupper. Failurestopsbeforeactualbytes.',scope='Exact necessary image/equalityclosure. Everydisjointsupport forces a distinct releasedtarget. A replayedclosureupper isexplicitlynotafullencoderupper. No plaintext, exactminimum, matchednullrank orFITlabel isclaimedfromboundsalone.',prediction='Test whetheratleast5copytargets mustbereleased forall16orientations of eachpoweredhost. No parameter isselectedfromthisboundcall. CalibratedallnineframingandearlierS3rootdeaths arealreadyknown.'))
 checkpoint('BOUND_FREEZE1230 powered host closure release bounds before raw packets');pushed('BOUND_FREEZE1230')
 from s3c1230_release_bounds import bound
 units=[]
 for d in powered:
  for n in [0,1]:
   clock('bound_positive_unit',True);spec,a=release_plant(d,'EN',1230000982000+d['index']*10+n,n,'P_ALL');assert physical(d,a['key'],a['sigma'],a['plaintext'])==spec['ct'];b=bound(d,spec['ct'])
   for pool,z in b['summary'].items():
    if pool=='P_ALL':assert z['lower']is not None and z['lower']<=n,(d['name'],n,z)
   units.append(dict(name=d['name'],count=n,summary=b['summary'],seconds=b['seconds']))
 dump('RELEASE_BOUND_CONTROLS1230',dict(utc=utc(),status='PASS',rows=units))
 packets=[];p=pins['Eye'];assert pin(ROOT/p['path'])==p;packets.append(('Eye',read(ROOT/p['path'])['ct']))
 for row in pins['parents']['rows']:
  p=row['input'];assert pin(ROOT/p['path'])==p;packets.append(('parent'+str(row['case']),read(ROOT/p['path'])['ct']))
 wave([('bound_batch_'+str(j),dict(hosts=ds[j::2],packets=packets),600)for j in range(2)],'powered_release_bounds','s3c1230_release_bounds.py',cutoff=end)
 rows=[]
 for d in ds:
  for label,ct in packets:
   pp=G/'outputs'/('bound_'+d['name']+'_'+label+'.json')
   if pp.exists():
    z=read(pp);rows.append(dict(name=d['name'],index=d['index'],round=d['transport_round'],packet=label,summary=z['summary'],seconds=z['seconds'],proof=pin(pp)))
 dump('RELEASE_BOUNDS1230',dict(utc=utc(),status='COMPLETE'if len(rows)==9*len(ds)else'PARTIAL_STAGE_OR_BATCH_CAP',rows=rows,expected=9*len(ds),scope='Necessaryimageclosurebounds, no full-state orreadableplaintextclaim.'));checkpoint('powered actual closure release bounds sealed')

def run_main():
 clock('release_main',True);p=read(R/'RELEASE_ROOT_PILOT1230.json');names=p['main_panel_authorized'];assert names;end=min(CUTOFF,dt.datetime.fromisoformat(p['stage_end']));ds=[d for d in hosts()if d['name']in names]
 run_bound_calls(ds,end)
 dump('RELEASE_MAIN_FREEZE1230',dict(utc=utc(),powered=pin(R/'RELEASE_ROOT_PILOT1230.json'),laws=ds,stage_end=end.isoformat(),cap=60,seed_base=1230008800000,pools=POOLS,validation='50 EN+50 FI at0/1/2/4 per poweredT1law and eachpool. Legalzero controls certifyexact0; positivecostsolvers get no plantedkey/mask. Onevariants use exact-root-supported oracle;2/4 use originalfull-host CP objective.30 independentrestricted-naming brute-forceagreements are pinned. Alloutputssealedbeforeanswers.',tiny=pin(R/'TINY_RELEASE_AGREEMENTS1230.json'),actual='The separatelypushed BOUND_FREEZE1230 schedules the exact image-closure lower/upper bound calls first, to preserve a concreteactualresult in the finite stage. They are not full-state decoder calls. Full minimum and nullthreshold labels still require the complete mainpanels.',nulls='Afteractualcalls,100clause-pattern and50realizablenulls perlaw/pool; no fitlabels unless requiredmainpanels and comparable bounds are complete.',solver=pin(ROOT/'scripts/s3c1230_release.py'),one_solver=pin(ROOT/'scripts/s3c1230_release_pruned.py'),success='k_min only when certifiedlower=independentlyreplayedlegalupper. No UNKNOWNminimum, unrunpanel or unmatchednull can authorizeFIT_FEW or decoder.'))
 checkpoint('RELEASE_MAIN_FREEZE1230 conditional validation within remaining stage budget');entries=[];zero=[];answers={}
 for d in ds:
  for pool in ['P_S3','P_ALL']:
   for j in range(100):
    lang=('EN','FI')[j%2]
    for count in [0,1,2,4]:
     seed=1230008800000+d['index']*10000+(1000 if pool=='P_ALL'else 0)+j*4+[0,1,2,4].index(count);spec,a=release_plant(d,lang,seed,count,pool);tag='release_main_'+d['name']+'_'+pool+'_'+str(j)+'_'+str(count);write(G/'answers'/(tag+'.json'),a)
     if count==0:assert valid_ties(a['plaintext'],[])and physical(d,a['key'],a['sigma'],a['plaintext'])==spec['ct'];zero.append(dict(tag=tag,language=lang,k_min=0));continue
     spec['max_cost']=count;spec['oracle_one']=count==1;entries.append((tag,spec,60));answers[tag]=pin(G/'answers'/(tag+'.json'))
 dump('RELEASE_MAIN_INPUT_SEAL1230',dict(utc=utc(),zeros=zero,answers=answers));outs=wave(entries,'release_main_validation','s3c1230_release_dispatch.py',cutoff=end);dump('RELEASE_MAIN_OUTPUT_SEAL1230',dict(utc=utc(),outputs={t:pin(G/'outputs'/(t+'.json'))for t in outs},sealed_before_answers=True));cases=[]
 for tag,spec,cap in entries:
  o=outs[tag];a=read(G/'answers'/(tag+'.json'));w=o.get('witness')
  if w:assert valid_ties(w['plaintext'],w['V'])and physical(spec['host'],w['key'],w['sigma'],w['plaintext'])==spec['ct']
  cases.append(dict(tag=tag,status=o['status'],k_min=o.get('k_min'),lower=o.get('lower'),upper=o.get('upper'),seconds=o['seconds'],legal_upper=bool(w),planted_count=a['count']))
 complete=all(x['status']!='UNRUN_TIME_LIMIT'for x in cases);remaining=(end-dt.datetime.now(dt.timezone.utc)).total_seconds()
 if not complete or remaining<75:
  dump('RELEASE_MAIN1230',dict(utc=utc(),status='INCOMPLETE_STAGE_TIME_LIMIT',zero_controls=len(zero),cases=cases,unrun_validation=sum(x['status']=='UNRUN_TIME_LIMIT'for x in cases),actual_Eye_calls=sum(x['packet']=='Eye'for x in read(R/'RELEASE_BOUNDS1230.json')['rows'])if(R/'RELEASE_BOUNDS1230.json').exists()else 0,parent_calls=sum(x['packet']!='Eye'for x in read(R/'RELEASE_BOUNDS1230.json')['rows'])if(R/'RELEASE_BOUNDS1230.json').exists()else 0,clause_pattern_nulls=0,realizable_nulls=0,fit_labels_withheld=True,blocker='The same90-minuteStage3limit: nextunchanged60scall+15slaunch cannotfit. No mainminimum or threshold is inferred from unrun panels.'));checkpoint('release main partial at exact90-minute stage boundary');return
 # A completed validation panel is required before actual pricing. If this
 # branch becomes reachable, its actual/null continuation must be frozen as
 # concrete calls, not silently replaced by a root-only witness.
 dump('RELEASE_MAIN_CONTINUATION1230',dict(utc=utc(),status='VALIDATION_COMPLETE_CONTINUE_ACTUAL_AND_NULLS',stage_end=end.isoformat(),remaining=remaining,laws=names));checkpoint('release main validation complete before actual pricing')
