import json,datetime,hashlib,statistics,collections
from pathlib import Path
from scipy.stats import beta
p=Path('results/k0_edit_pair_13run_screen_20261030');g=p/'generated'
def save(name,x): (p/name).write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def canon(x): return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def cp(h,n): return [0 if not h else float(beta.ppf(.025,h,n-h+1)),1 if h==n else float(beta.ppf(.975,h+1,n-h))]
raw=json.loads((g/'main.json').read_text()); rebuild=json.loads((g/'rebuild/main.json').read_text()); subset=[x for x in raw if x['seed']%1000<32]; assert len(subset)==len(rebuild)==1024 and canon(subset)==canon(rebuild)
save('REBUILD.json',{'status':'PASS','empty_directory':'generated/rebuild','selection':'first 32 per arm/language, 1024 pairs total','comparison':'canonical JSON sorted keys, compact separators, no NaN','sha256':hashlib.sha256(canon(rebuild).encode()).hexdigest()})
arms=list(dict.fromkeys(x['arm'] for x in raw));results={}; logs=[]
for lang in ['en','fi']:
 results[lang]={}
 for arm in arms:
  z=[x for x in raw if x['lang']==lang and x['arm']==arm];assert len(z)==512
  hit=sum(x['Lmax']>=13 for x in z);near=sum(x['near13'] for x in z);seen=[x['first_equality'] for x in z if x['first_equality'] is not None]
  traces=[]
  for x in z[:32]:
   eq=x['eq']; d=next(i for i,v in enumerate(eq) if not v); starts=[i for i in range(d+1,min(d+65,len(eq))-12) if all(eq[i:i+13])]; post=[i for i in starts if i>x['last'] and (arm!='exact_mask' or i+12<=x['last']+13)]
   sizes=[x['moved'][24+x['replacements'][0]['length']-1]]
   if len(x['replacements'])==2:sizes.append(x['moved'][x['last']])
   traces.append({'seed':x['seed'],'moved_after_edits':sizes,'Lmax':x['Lmax'],'post_initial_run':x['post_initial_run'],'runs13_starts':starts,'shared_tail_runs13_starts':post,'shared_tail_run_start_moved':[x['moved'][i-1] for i in post]})
  logs.extend([{'language':lang,'arm':arm,**x} for x in traces]); dist=collections.Counter(x['post_initial_run'] for x in z)
  results[lang][arm]={'n':512,'Lmax13_hits':hit,'Lmax13_p':hit/512,'cp95':cp(hit,512),'near_last_edit13_hits':near,'near_last_edit13_p':near/512,'post_edit_initial_run_distribution':dict(sorted(dist.items())),'mean_first_equality_observed':statistics.mean(seen) if seen else None,'first_equality_censored_at_64':512-len(seen),'restricted_mean_first_equality_65_for_no_hit':statistics.mean(x['first_equality'] or 65 for x in z),'identity_by':{str(t):sum(x['identity'+str(t)] for x in z)/512 for t in (13,32,64)},'trace32':{'run13_pairs':sum(bool(t['shared_tail_runs13_starts']) for t in traces),'with_nonidentity_at_start':sum(any(v>0 for v in t['shared_tail_run_start_moved']) for t in traces),'with_identity_at_start':sum(any(v==0 for v in t['shared_tail_run_start_moved']) for t in traces)}}
# Preregistered rule: every named edit length <=4, and exact mask, qualify.
eligible=[results[l][a] for l in results for a in arms if a not in ('single5','single6')]
if any(x['Lmax13_p']>=.05 and x['cp95'][0]>=.02 for x in eligible): verdict='EDIT_PAIR_13RUN_ROUTINE'
elif all(x['Lmax13_p']<.05 for l in results.values() for x in l.values()) and any(x['Lmax13_hits'] for l in results.values() for x in l.values()): verdict='EDIT_PAIR_13RUN_RARE'
elif not any(x['Lmax13_hits'] for l in results.values() for x in l.values()): verdict='EDIT_PAIR_13RUN_ABSENT'
else: verdict='UNCLASSIFIED_BY_DECLARED_RULE'
save('COUNTS.json',{'verdict':verdict,'arms':results,'first_equality_convention':'1-based after final edit; null means none within 64; restricted value 65','confidence':'descriptive Clopper-Pearson 95%; repeated books','post_edit_run':'initial consecutive equality count immediately after last edit, truncated at 64; exact mask becomes independent after 13'})
save('MECHANISM.json',{'definition':'moved sites compare two deck arrays; run start checks state immediately before first equality; 32 per arm/language','traces':logs})
with (p/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':'stage3_and_4_analysis_complete','utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})+'\n')
print('VERDICT',verdict)
for arm in arms:
 print(arm,*(f"{results[l][arm]['Lmax13_hits']}/512 [{results[l][arm]['cp95'][0]:.3f},{results[l][arm]['cp95'][1]:.3f}]" for l in ['en','fi']))
print('trace counts',sum(r['trace32']['with_nonidentity_at_start'] for l in results.values() for r in l.values()),sum(r['trace32']['with_identity_at_start'] for l in results.values() for r in l.values()))
