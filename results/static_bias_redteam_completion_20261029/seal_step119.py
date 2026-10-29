import json,hashlib,pathlib,datetime
P=pathlib.Path('results/static_bias_redteam_completion_20261029'); old=json.loads(pathlib.Path('results/static_bias_redteam_20261029/PROTOCOL.json').read_text());
def allocate(base,n):
 ids=[];en=fi=0;t=base
 while en<n//2 or fi<n//2:
  if t%9<3 and en<n//2:ids.append(t);en+=1
  elif t%9>=3 and fi<n//2:ids.append(t);fi+=1
  t+=1
 return ids
p={'status':'FROZEN','task':'step119 synthetic Hb m20 independent replication','sealed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'model':old['model'],'framing':old['framing'],'source':'exact shared step105 Q.source arm A, original factory key, transcript and favourites, no replacements','pilot_trials':allocate(119000000,32),'confirm_trials':allocate(119100000,256),'strengths':[0,1.6],'paired_permutation':{'seed':119900001,'n':9999,'test':'one-sided sign permutation of paired mean differences, plus-one p; b then C6, both p<.01'},'corner':'b>=110.904 and S2<=66','triple':'corner and C6>=32.5091324','core':'corner>=96 and triple>=64 of 256; all required validation passes','card':'six scalar central 95% nearest ranks 7/250; six fixed structure items each >=26/256; S2 66 containment separately; strata and leave-one-book-out descriptive','validation':'24 saved replay packets; 16 authenticated m8 controls; first 32 confirmation packets scatter and direct score; seal packet hash before comparisons','time':'3h awake from 13:58:39Z, 120-minute implementation/replay ceiling, reserve 20min closeout; no confirmation unless pilot and time forecast pass','forecast':'1.5 times slowest pilot packet times 512, plus 20 minutes for detector and scatter, plus 20 minutes delivery; confirmation only when that sum fits until 16:58:39Z', 'pins':{}}
for f in ['factory_step119.cjs','replay_step119.py','mask_audit_step119.py','detector_step119.cjs','score_replay_step119.py','study_step119.py','detect_step119.cjs','aggregate_step119.py','scatter_replay_step119.py','dependencies_step119.py','auth_step119.py','SHARED_COMPONENTS.json','AUTHENTICATION.json']:
 p['pins'][f]=hashlib.sha256((P/f).read_bytes()).hexdigest()
p['historical_allowlist']=old['pins'];p['original_protocol_sha256']='cb2baf7ca6f63518ce00c3dfd43cefe31b6d3a17a71cbb18684d4ef75e48f0c3';p['component_hashes_in']=p['pins']['SHARED_COMPONENTS.json'];
(P/'PROTOCOL.json').write_text(json.dumps(p,indent=2)+'\n');(P/'PROTOCOL.sha256').write_text(hashlib.sha256((P/'PROTOCOL.json').read_bytes()).hexdigest()+'  PROTOCOL.json\n');print('sealed',p['sealed_utc'])
