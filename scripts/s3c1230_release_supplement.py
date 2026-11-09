"""Fresh one-cell root-supported release pilot, within the same90-minute stage."""
from s3c1230_release import *
from s3c1230_jobs import wave

def freeze():
 f=read(R/'RELEASE_FREEZE1230.json');end=dt.datetime.fromisoformat(f['utc'])+dt.timedelta(minutes=90)
 dump('RELEASE_ROOT_FREEZE1230',dict(utc=utc(),stage_end=end.isoformat(),original=pin(R/'RELEASE_FREEZE1230.json'),original_outputs_preserved=True,reason='Original calls reportUNKNOWN with no complete legal upper witness. No planted one-variant answer is read to design this exact propagation improvement.',solver=pin(ROOT/'scripts/s3c1230_release_pruned.py'),proof='Every repair must hit a supporting copy target of each exact root contradiction; test each supported single target. Reject an orientation only after all its possible one-cell repairs reject. Remaining domains are conditional necessary restrictions. Every reported upper remains a full legal host witness.',validation=pin(ROOT/'scripts/s3c1230_tiny.py'),laws=f['laws'],pool=POOLS['P_ALL'],cap=60,seed_base=1230008000000,development_seeds=[1230000980000,1230000990999],source=pin(R/'SOURCES1230.json'),grading='20freshzero controls/law independently certifyexact0;10EN+10FI onevariants/law input-only solver; >=8/10perlanguage mustexactlylocalize target at exactmin1 within60seconds, fullindependentreencryption. All80outputssealedbeforeanswerreveal. Unknownandunruncountfail. No gatecredit.',main_panel='Only if powered, a separate frozen main panel is attempted in the remaining same90-minute stage; noStage3time extension.'))
 checkpoint('RELEASE_ROOT_FREEZE1230 fresh exact-core pilot and tiny enumeration')

def supplement():
 name='RELEASE_ROOT_FREEZE_V2_1230'if(R/'RELEASE_ROOT_FREEZE_V2_1230.json').exists()else'RELEASE_ROOT_FREEZE1230'
 f=read(R/(name+'.json'));pushed(name);end=min(CUTOFF,dt.datetime.fromisoformat(f['stage_end']));clock('release_root_supplement',True)
 if (end-dt.datetime.now(dt.timezone.utc)).total_seconds()<75:
  dump('RELEASE_ROOT_PILOT1230',dict(utc=utc(),status='UNRUN_STAGE_TIME_LIMIT',rows=[],main_panel_authorized=[]));return
 from s3c1230_tiny import run_tiny
 run_tiny()
 from s3c1230_release_pruned import solve_pruned
 units=[]
 for d in f['laws']:
  for n in [0,1]:
   spec,a=release_plant(d,'EN',1230000980000+d['index']*10+n,n,'P_ALL');spec.update(keys=[a['key']],sigma=a['sigma'],max_cost=1);o=solve_pruned(spec,60);assert o.get('k_min')==n,(d['name'],n,o);assert set(map(tuple,o['witness']['V']))==set(map(tuple,a['V']));assert physical(d,o['witness']['key'],o['witness']['sigma'],o['witness']['plaintext'])==spec['ct'];units.append(dict(name=d['name'],count=n,k_min=o['k_min'],seconds=o['seconds']))
 dump('RELEASE_ROOT_SUPPLIEDKEY_CHECK1230',dict(utc=utc(),status='PASS',rows=units,owner_gate_credit=False))
 entries=[];zero=[]
 for d in f['laws']:
  for j in range(20):
   lang=('EN','FI')[j%2];seed=f['seed_base']+d['index']*10000+j;spec,a=release_plant(d,lang,seed,0,'P_ALL');assert valid_ties(a['plaintext'],[])and physical(d,a['key'],a['sigma'],a['plaintext'])==spec['ct'];zero.append(dict(name=d['name'],case=j,language=lang,k_min=0,exact_witness=True));write(G/'answers'/('rootrelease_zero_'+d['name']+'_'+str(j)+'.json'),a)
   spec,a=release_plant(d,lang,seed+1000,1,'P_ALL');spec['max_cost']=1;tag='rootrelease_'+d['name']+'_'+str(j);write(G/'answers'/(tag+'.json'),a);entries.append((tag,spec,60))
 dump('RELEASE_ROOT_INPUT_SEAL1230',dict(utc=utc(),zero=zero,inputs=[dict(tag=t,sha256=hashlib.sha256(json.dumps(s,sort_keys=True).encode()).hexdigest())for t,s,c in entries]));outs=wave(entries,'root_supported_release_pilot','s3c1230_release_pruned.py',cutoff=end);dump('RELEASE_ROOT_OUTPUT_SEAL1230',dict(utc=utc(),outputs={t:pin(G/'outputs'/(t+'.json'))for t in outs},sealed_before_answers=True));rows=[]
 for d in f['laws']:
  cases=[]
  for j in range(20):
   tag='rootrelease_'+d['name']+'_'+str(j);o=outs[tag];a=read(G/'answers'/(tag+'.json'));w=o.get('witness');selected=(w or{}).get('V');good=o.get('k_min')==1 and set(map(tuple,selected or[]))==set(map(tuple,a['V']))and o['seconds']<=60
   if w:
    ct=read(G/'inputs'/(tag+'.json'))['ct'];assert valid_ties(w['plaintext'],w['V'])and physical(d,w['key'],w['sigma'],w['plaintext'])==ct
   assert o.get('lower',0)is None or o.get('lower',0)<=1,'UNSOUND_BOUND_ON_PLANTED_LEGAL_ONE_RELEASE'
   cases.append(dict(case=j,language=a['language'],status=o['status'],lower=o.get('lower'),upper=o.get('upper'),k_min=o.get('k_min'),seconds=o['seconds'],localized=good,planted=a['V'],selected=selected,complete_legal_witness=bool(w)))
  n={lang:sum(x['localized']for x in cases if x['language']==lang)for lang in ['EN','FI']};rows.append(dict(name=d['name'],index=d['index'],zero_exact=20,one=cases,localized=n,POWERED=min(n.values())>=8))
 dump('RELEASE_ROOT_PILOT1230',dict(utc=utc(),rows=rows,status='POWERED'if any(x['POWERED']for x in rows)else'UNPOWERED',main_panel_authorized=[x['name']for x in rows if x['POWERED']],stage_end=f['stage_end']));checkpoint('fresh root-supported release power pilot sealed and graded')
 if any(x['POWERED']for x in rows):
  dump('MAIN_PANEL_REQUIRED1230',dict(utc=utc(),names=[x['name']for x in rows if x['POWERED']],stage_end=f['stage_end'],reason='Complete budgeted mainpanel before Stage4 if time remains.'))
  from s3c1230_release_main import run_main
  run_main()
if __name__=='__main__':freeze()if sys.argv[1]=='freeze'else supplement()
