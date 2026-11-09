"""Power prerequisite for legal continuing-host puzzle release costs."""
from s3c1230_release import *
from s3c1230_jobs import wave

def freeze():
 stage=read(R/'STAGE1_1230.json');assert all(x['verdict']=='DIES_WITH_PARENTS'for x in stage['rows'])
 ds=[next(d for d in hosts()if d['index']==i and d['transport_round']==1)for i in [13,2,6,15]]
 dump('RELEASE_FREEZE1230',dict(utc=utc(),laws=ds,pools=POOLS,model='Original full legal continuing-host R, retained opening/mask ties, and each original copy edge guarded by one boolean per actual target cell; shared target cost across overlaps. Release removes all incomingcopy edges at that target; the cell remains available as a source. No chart proxy or root-only witness counts as a legal upper bound.',provenance=pin(G/'pins/tie_provenance.json'),code=[pin(ROOT/('scripts/s3c1230_'+s+'.py'))for s in ['release','release_model','release_campaign','jobs']],pilot='Per transport law:10 EN+10 FI at0 and10 EN+10 FI at1.0-variant exactzero is independently physically reencryped complete legal planted witness.1-variant input-only minimum solver gets no answer/key; alloutputs sealed before grading. P_ALL is the prerequisite superset pool; failure prevents either full pool panel.',pilot_cap_seconds=60,max_cost=1,pilot_power='Every0variant legal witness exactkmin0; atleast8of10perlanguage onevariant cases must return exactkmin1 and the planted targetcell, with independently replayed complete legal host witness. UNKNOWN counts fail. Representative T1 must pass before extending grouped laws to all rounds.',seed_base=1230003000000,main_if_powered='50plants perlanguage at0/1/2/4 per law and both pools;30bruteforceagreements; Eye+8parents;100clause-pattern+50realizablenulls, separately frozen before actual bytes.',stage_minutes=90,scope='RepresentativeT1 power prerequisite only. A failedpilot supplies no release cost, no FIT label, no model exclusion. Unknown search results stayUNKNOWN.'))
 checkpoint('RELEASE_FREEZE1230 full-host target costs and fresh power pilot');pushed('RELEASE_FREEZE1230')

def pilot():
 f=read(R/'RELEASE_FREEZE1230.json');pushed('RELEASE_FREEZE1230');start=dt.datetime.now(dt.timezone.utc);end=min(CUTOFF,start+dt.timedelta(minutes=90));entries=[];zero=[]
 for d in f['laws']:
  for j in range(20):
   lang=('EN','FI')[j%2];seed=f['seed_base']+d['index']*10000+j
   spec,answer=release_plant(d,lang,seed,0,'P_ALL');assert valid_ties(answer['plaintext'],[]);assert physical(d,answer['key'],answer['sigma'],answer['plaintext'])==spec['ct'];zero.append(dict(name=d['name'],case=j,language=lang,k_min=0,lower=0,upper=0,proof='Nonnegative release count and independently replayed legal full-host zero-release planted witness. No fitted recovery claim.'));write(G/'answers'/('release_zero_'+d['name']+'_'+str(j)+'.json'),answer)
   spec,answer=release_plant(d,lang,seed+1000,1,'P_ALL');spec['max_cost']=1;tag='releasepilot_'+d['name']+'_'+str(j);write(G/'answers'/(tag+'.json'),answer);entries.append((tag,spec,60))
 dump('RELEASE_PILOT_INPUT_SEAL1230',dict(utc=utc(),zero=zero,one_inputs=[dict(tag=t,sha256=hashlib.sha256(json.dumps(s,sort_keys=True).encode()).hexdigest())for t,s,c in entries]));outs=wave(entries,'release_power_pilot','s3c1230_release.py',cutoff=end);dump('RELEASE_PILOT_OUTPUT_SEAL1230',dict(utc=utc(),outputs={t:pin(G/'outputs'/(t+'.json'))for t in outs},sealed_before_answers=True));rows=[]
 for d in f['laws']:
  cases=[]
  for j in range(20):
   tag='releasepilot_'+d['name']+'_'+str(j);o=outs[tag];a=read(G/'answers'/(tag+'.json'));selected=(o.get('witness')or{}).get('V');localized=o.get('k_min')==1 and set(map(tuple,selected or[]))==set(map(tuple,a['V']));verified=False
   if o.get('witness'):
    w=o['witness'];ct=read(G/'inputs'/(tag+'.json'))['ct'];assert physical(d,w['key'],w['sigma'],w['plaintext'])==ct;assert valid_ties(w['plaintext'],w['V']);verified=True
   cases.append(dict(case=j,language=a['language'],status=o['status'],k_min=o.get('k_min'),lower=o.get('lower'),upper=o.get('upper'),localized=localized,full_legal_witness=verified,seconds=o['seconds'],selected=selected,planted=a['V']))
  counts={lang:sum(x['localized']and x['full_legal_witness']for x in cases if x['language']==lang)for lang in ['EN','FI']};powered=min(counts.values())>=8;rows.append(dict(name=d['name'],index=d['index'],zero_exact=20,one=cases,localized=counts,POWERED=powered));print('RELEASE_POWER',d['name'],counts,powered,flush=True)
 dump('RELEASE_PILOT1230',dict(utc=utc(),rows=rows,zero_total=len(zero),status='POWERED'if any(x['POWERED']for x in rows)else'UNPOWERED',main_panel_authorized=[x['name']for x in rows if x['POWERED']],actual_Eye_release_calls=0,seconds=(dt.datetime.now(dt.timezone.utc)-start).total_seconds()));checkpoint('release-cost power prerequisite sealed and graded')
if __name__=='__main__':freeze()if sys.argv[1]=='freeze'else pilot()
