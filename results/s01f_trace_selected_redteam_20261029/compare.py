import json,hashlib,collections,os,datetime
base='results/s01f_trace_selected_redteam_20261029/'
old='/Users/vycdev/code/NoitaEyePuzzle-lane7/results/s01f_copy_failure_traces_20261029/'
manifest=json.load(open(old+'GENERATED_MANIFEST.json')); entry=next(x for x in manifest['files'] if x['path']=='generated/census_final.json'); raw=open(old+entry['path'],'rb').read();assert len(raw)==entry['bytes'] and hashlib.sha256(raw).hexdigest()==entry['sha256']
prior=json.loads(raw); packets=[json.loads(x) for x in open('results/s01_favoured_face_screen_20261029/generated/pilot_packets.jsonl')]; packet={(p['trial'],p['id']):p['S'] for p in packets}; alternate=[]; summary=json.load(open(old+'SUMMARY.json')); own=json.load(open(base+'generated/census.json'));counts=collections.Counter(); discrepancies=[]; unverified=collections.Counter()
index={(r['trial'],r['a'],r['b'],r['i'],r['j'],r['n'],r['opening']):r for r in prior['records'] if r['trial'] in {o['trial'] for o in own}}
def ck(cond,field,key):
 counts[field+'_checked']+=1
 if not cond:counts[field+'_discrepancy']+=1;discrepancies.append({'window':key,'field':field})
def check_state(s,obs,h,key,where):
 ck([z['h'] for z in s]==h['phase'],where+'_phase',key);ck([z['prev'] for z in s]==h['previous'],where+'_prev',key);ck([z['locks'] for z in s]==h['locks'],where+'_locks',key);ck([z['queue'] for z in s]==h['queues'],where+'_queues',key)
 leftcoord={z['label']:z['x'] for z in s[0]['coords']}; rightcoord={z['x']:z['label'] for z in s[1]['coords']}; ck(all(z['left']==s[0]['bank'][i] and z['right']==s[1]['bank'][i] and z['mapped']==rightcoord[leftcoord[z['left']]] for i,z in enumerate(h['bank'])) and len(h['bank'])==len(s[0]['bank']),where+'_bank',key)
 for own_name,old_name in [('guard','guard_compatible'),('bank','bank_equivariant'),('lock','lock_equal'),('queue','queue_equal')]:ck(obs[own_name]==h[old_name],where+'_'+own_name,key)
 rev=h['ranking_reversal'];ck(bool(obs['witness'])==bool(rev),where+'_reversal_presence',key)
 if rev:
  # Independently validate the historical coordinate witness, which can differ from our first witness.
  maps=[{v['x']:(i,v) for i,v in enumerate(z['coords'])} for z in s];xy=[v['x'] for v in rev['left']]; valid=xy==[v['x'] for v in rev['right']]
  for side in range(2):
   for z in rev[['left','right'][side]]:
    v=maps[side][z['x']][1];valid &= (z['pr']==v['prio'] and z['lock']==v['lock'] and bool(z['member'])==v['member'] and z['score']==v['score'])
  p=[maps[0][xy[0]][0],maps[0][xy[1]][0],maps[1][xy[0]][0],maps[1][xy[1]][0]]
  valid &= p==rev['positions'] and (p[0]-p[1])*(p[2]-p[3])<0 and maps[0][xy[0]][1]['lock']==maps[0][xy[1]][1]['lock'] and maps[1][xy[0]][1]['lock']==maps[1][xy[1]][1]['lock'] and any(maps[0][x][1]['member']!=maps[1][x][1]['member'] for x in xy)
  ck(valid,where+'_reversal_witness',key)
 unverified[where+'_full_ranked_coordinates_not_stored']+=1
for o in own:
 for w in o['rows']:
  key=(o['trial'],w['b'],w['c'],w['x'],w['y'],w['len'],False); h=index.pop(key,None);ck(h is not None,'eligible_geometry',key)
  if h is None:continue
  ck(w['nonoverlap']==(not h['overlap']),'overlap',key)
  for i,name in enumerate(['S01','S01F']):
   z=w['arms'][i];v=h['arms'][name];c=z['conflict'];ck((c['at'] if c else w['len'])==v['prefix'],'prefix_'+name,key)
   if c:
    ck([c['earlier'],c['at']]==v['contradiction'],'conflict_positions_'+name,key);ck(('source' if v['kind']=='source' else 'inverse')==c['nature'],'conflict_nature_'+name,key);ck([[w['x']+c['earlier'],w['y']+c['earlier']],[w['x']+c['at'],w['y']+c['at']]]==v['absolute'],'absolute_'+name,key)
    if [c['earlier'],c['at']]!=v['contradiction'] or ('source' if v['kind']=='source' else 'inverse')!=c['nature']:
     e,t=v['contradiction'];S=packet[(o['trial'],name)];arrows=[[S[w['b']][w['x']+q],S[w['c']][w['y']+q]] for q in [e,t]];valid=(arrows[0][0]==arrows[1][0] and arrows[0][1]!=arrows[1][1]) if v['kind']=='source' else (arrows[0][1]==arrows[1][1] and arrows[0][0]!=arrows[1][0]);ck(valid and t==c['at'],'alternate_conflict_valid',key);alternate.append({'window':key,'arm':name,'own':c,'historical':{'earlier':e,'at':t,'kind':v['kind']},'historical_arrows':arrows,'own_arrows':z['arrows']})
    check_state(z['failure'],z['failure_observation'],v['at_failure'],key,name+'_failure');unverified['historical_conflicting_arrow_values_not_stored']+=1
   else:ck(v['kind']=='censored' and v['contradiction'] is None,'censor_'+name,key)
   check_state(z['start'],z['start_observation'],v['start'],key,name+'_start')
 for w in o['controls']:
  key=(o['trial'],w['b'],w['c'],w['x'],w['y'],w['len'],True);ck(index.pop(key,None) is not None,'opening_geometry',key)
  unverified['opening_control_states_not_rebuilt']+=1
for k in index:discrepancies.append({'window':k,'field':'missing_own_geometry'});counts['missing_own_geometry']+=1
joint=collections.Counter();flags=collections.Counter(); languages=collections.Counter();strict=collections.Counter()
for o in own:
 for w in o['rows']:
  fails=tuple(z['conflict'] is not None for z in w['arms']);joint[str(fails)]+=1;languages[o['language']]+=1;strict[str(w['nonoverlap'])]+=1
  for i,z in enumerate(w['arms']):
   if z['conflict']:
    flags[f'{i}:fail']+=1;ob=z['failure_observation'];bits=[not ob['guard'],not ob['lock'],not ob['queue'],bool(ob['witness'])]
    for name,b in zip(['guard','lock','queue','reversal'],bits):flags[f'{i}:{name}']+=b
    flags[f'{i}:multiple']+=sum(bits)>1;flags[f'{i}:none']+=sum(bits)==0
result={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'prior_manifest_sha256':entry['sha256'],'eligible':sum(joint.values()),'opening_controls':sum(len(o['controls']) for o in own),'joint':dict(joint),'language':dict(languages),'strict_nonoverlap':dict(strict),'failure_flags':dict(flags),'comparison_counts':dict(counts),'unverified':dict(unverified),'discrepancies':discrepancies,'alternative_conflicts':alternate,'summary_opened':bool(summary),'status':'DISCREPANCY' if discrepancies else 'PASS_WITH_UNVERIFIED_FIELDS'}
open(base+'COMPARISON.json','w').write(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2)[:7000])
