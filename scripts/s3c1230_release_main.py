"""Budgeted conditional main release panel; caps and90-minute stage preserved."""
from s3c1230_release import *
from s3c1230_jobs import wave

def run_main():
 clock('release_main',True);p=read(R/'RELEASE_ROOT_PILOT1230.json');names=p['main_panel_authorized'];assert names;end=min(CUTOFF,dt.datetime.fromisoformat(p['stage_end']));ds=[d for d in hosts()if d['name']in names]
 dump('RELEASE_MAIN_FREEZE1230',dict(utc=utc(),powered=pin(R/'RELEASE_ROOT_PILOT1230.json'),laws=ds,stage_end=end.isoformat(),cap=60,seed_base=1230008800000,pools=POOLS,validation='50 EN+50 FI at0/1/2/4 per poweredT1law and eachpool. Legalzero controls certifyexact0; positivecostsolvers get no plantedkey/mask. Onevariants use exact-root-supported oracle;2/4 use originalfull-host CP objective.30 independentrestricted-naming brute-forceagreements are pinned. Alloutputssealedbeforeanswers.',tiny=pin(R/'TINY_RELEASE_AGREEMENTS1230.json'),actual='After validation, Eyeand8parents under each admittedround of anypoweredlaw, onlyafterthispushedfreeze. No actualcall is launched if full60s+15slaunchtime cannotfit within thissame90-minute stage.',nulls='Afteractualcalls,100clause-pattern and50realizablenulls perlaw/pool; no fitlabels unless requiredmainpanels and comparable bounds are complete.',solver=pin(ROOT/'scripts/s3c1230_release.py'),one_solver=pin(ROOT/'scripts/s3c1230_release_pruned.py'),success='k_min only when certifiedlower=independentlyreplayedlegalupper. No UNKNOWNminimum, unrunpanel or unmatchednull can authorizeFIT_FEW or decoder.'))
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
  dump('RELEASE_MAIN1230',dict(utc=utc(),status='INCOMPLETE_STAGE_TIME_LIMIT',zero_controls=len(zero),cases=cases,unrun_validation=sum(x['status']=='UNRUN_TIME_LIMIT'for x in cases),actual_Eye_calls=0,parent_calls=0,clause_pattern_nulls=0,realizable_nulls=0,fit_labels_withheld=True,blocker='The same90-minuteStage3limit: nextunchanged60scall+15slaunch cannotfit. No mainminimum or threshold is inferred from unrun panels.'));checkpoint('release main partial at exact90-minute stage boundary');return
 # A completed validation panel is required before actual pricing. If this
 # branch becomes reachable, its actual/null continuation must be frozen as
 # concrete calls, not silently replaced by a root-only witness.
 dump('RELEASE_MAIN_CONTINUATION1230',dict(utc=utc(),status='VALIDATION_COMPLETE_CONTINUE_ACTUAL_AND_NULLS',stage_end=end.isoformat(),remaining=remaining,laws=names));checkpoint('release main validation complete before actual pricing')
