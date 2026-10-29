#!/usr/bin/env python3
"""Independent direct ciphertext lag recount and saved packet/score identity audit."""
import collections, datetime, json
from pathlib import Path
D=Path('/Users/vycdev/code')
roots=[('121',D/'NoitaEyePuzzle-lane2/results/tc_late_onset_20261029/generated','confirm'),('141',D/'NoitaEyePuzzle-lane4/results/tc_be3_redteam_20261029/generated','confirm'),('148',D/'NoitaEyePuzzle-lane2/results/marathon13_20261029/generated','screen'),('166',D/'NoitaEyePuzzle-lane6/results/tb3_fresh_shape_marginals_20261029/generated','main'),('124',D/'NoitaEyePuzzle-lane4/results/marathon12_20261029/generated','confirm')]
def rows(p):
 with open(p) as f:
  for line in f: yield json.loads(line)
def lag(s):
 c=[0]*64; o=[0]*64
 for i in range(9):
  for j in range(i+1,9):
   a,b=s[i],s[j]; d=0
   while d<min(len(a),len(b)) and a[d]==b[d]: d+=1
   if d==0 or d==min(len(a),len(b)): continue
   for k in range(1,65):
    if d+k>=min(len(a),len(b)): break
    o[k-1]+=1;c[k-1]+=a[d+k]==b[d+k]
 return c,o
cohorts={}; failures=[]; allpack={}
cohort_keys={'121_TB3':'tc_late_onset|confirm|TB3|none','121_TB6':'tc_late_onset|confirm|TB6|none','141_TB3':'tc_be3_redteam|confirm|TB3|none','148_Q4':'marathon13|screen|Q4|original','166_TB3':'tb3_fresh_shape_marginals|fresh|TB3|none'}
rev={v:k for k,v in cohort_keys.items()}
rescore={(rev[r['cohort']],r['trial']):r for r in rows(D/'NoitaEyePuzzle/results/canonical_saved_card_census_20261029/generated/RESCORED.jsonl') if r['cohort'] in rev}
compared=0
detector_inputs={r['uid']:r['S'] for r in rows(D/'NoitaEyePuzzle/results/canonical_saved_card_census_20261029/generated/census_detector_input.jsonl') if r['uid'].rsplit('|',1)[0] in rev}
compared_ciphertexts=0
for step,root,phase in roots:
 scores={(r['id'],r['trial'],r.get('control')):r for r in rows(root/(phase+'_scores.jsonl'))}
 for p in rows(root/(phase+'_packets.jsonl')):
  arm=p['id'];
  if (step,arm) not in [('121','TB3'),('121','TB6'),('141','TB3'),('148','Q4'),('166','TB3'),('124','O3')]: continue
  if step=='148' and (p.get('control') is not False or p.get('stage')!='screen'): continue
  name=step+'_'+arm; key=(arm,p['trial'],p.get('control')); s=scores.get(key)
  if s is None: failures.append([name,p['trial'],'missing score']);continue
  for k in ('language','book'):
   if p.get(k)!=s.get(k): failures.append([name,p['trial'],k])
  for k in ('key_hash','source_hash'):
   if k in s and p[k]!=s[k]: failures.append([name,p['trial'],k])
  c,o=lag(p['S']); bins=[sum(c[a:b]) for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]]
  if s.get('lag_counts') is not None and c!=s['lag_counts']: failures.append([name,p['trial'],'lag counts'])
  if s.get('opportunities') is not None and o!=s['opportunities']: failures.append([name,p['trial'],'lag opportunities'])
  if sum(bins[:4])!=s['S2']: failures.append([name,p['trial'],'S2'])
  if name in cohort_keys:
   q=rescore.get((name,p['trial']))
   if q is None: failures.append([name,p['trial'],'missing rescore'])
   else:
    compared+=1
    uid=cohort_keys[name]+'|'+str(p['trial'])
    if detector_inputs.get(uid)!=p['S']: failures.append([name,p['trial'],'detector ciphertext'])
    else: compared_ciphertexts+=1
    for field,actual in [('lag_counts',c),('opportunities',o),('counts',bins),('S2',sum(bins[:4]))]:
     if q[field]!=actual: failures.append([name,p['trial'],'rescore '+field])
    if q['language']!=p['language'] or str(q['book'])!=str(p['book']['id']): failures.append([name,p['trial'],'rescore identity'])
  cohorts.setdefault(name,[]).append(p);allpack[key]=p
expected={'121_TB3':256,'121_TB6':256,'141_TB3':256,'148_Q4':128,'166_TB3':256,'124_O3':256}
summary={}
for name,exp in expected.items():
 a=sorted(cohorts.get(name,[]),key=lambda p:p['trial']); ids=[p['trial'] for p in a]
 summary[name]={'n':len(a),'unique_trials':len(set(ids)),'languages':dict(collections.Counter(p['language'] for p in a)),'books':dict(sorted(collections.Counter(str(p['book']['id']) for p in a).items())),'source_hashes':len(set(p['source_hash'] for p in a)),'key_hashes':len(set(p['key_hash'] for p in a))}
 if len(a)!=exp or len(set(ids))!=exp: failures.append([name,'wrong cardinality or duplicate'])
a=sorted(cohorts['121_TB3'],key=lambda p:p['trial']);b=sorted(cohorts['121_TB6'],key=lambda p:p['trial'])
paired={'same_trial':sum(x['trial']==y['trial'] for x,y in zip(a,b)),'same_key':sum(x['key_hash']==y['key_hash'] for x,y in zip(a,b)),'same_language':sum(x['language']==y['language'] for x,y in zip(a,b)),'same_book':sum(x['book']==y['book'] for x,y in zip(a,b))}
r={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'cohorts':summary,'paired_121':paired,'failures':failures,'lag_counts_compared_when_present':True,'step172_rows_compared':compared,'step172_ciphertexts_compared':compared_ciphertexts,'note':'This is not the full identity, physical or structure audit.'}
Path(__file__).with_name('LAG_IDENTITY_AUDIT.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps({'cohorts':summary,'paired_121':paired,'failures':failures[:20],'failure_count':len(failures)}))
