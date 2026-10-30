from driver import *
import sys

def sensitivity(ss):
 templates=[s for s in ss if s['id']=='LF4'];rng=random.Random(399030000);hits=0;reps=2048;start=time.monotonic()
 for rep in range(reps):
  sample=[]
  for lang in ['en','fi']:
   pool=[s for s in templates if s['language']==lang]
   for _ in range(16):
    s=copy.deepcopy(rng.choice(pool));s.update(id='LF4',trial=399030000+32*rep+len(sample)//8,stage='artificial',control=False)
    a=copy.deepcopy(s);a['id']='TC6';remain=20
    for k in range(31,7,-1):
     add=min(remain,a['opportunities'][k]-a['lag_counts'][k]);a['lag_counts'][k]+=add;remain-=add
     if not remain:break
    assert remain==0;a['S2']=sum(a['lag_counts'][:32]);a['E8']=sum(a['lag_counts'][:8])/a['S2'];assert a['S2']==s['S2']+20
    a['counts']=[sum(a['lag_counts'][u:v]) for u,v in C.EDGES]
    for name,v in zip(MARGINAL_NAMES,C.marginals(a['counts'],a['bin_opportunities'])):a[name]=v
    a['D66']=C.deviance(a['counts'],a['bin_opportunities']);a.update(C.flags(a))
    for x in [s,a,dict(s,id='K0'),dict(s,id='TC4')]:
     sample.append(x);y=copy.deepcopy(x);y['id']+='_NULL';y['control']=True;sample.append(y)
  z=finalizer(json.loads(json.dumps(sample)),['TC6'],True);hits+=z['comparisons']['TC6']['S2_lift']['p']<.05/3
 lower=float(beta.ppf(.05,hits,reps-hits+1)) if hits else 0
 return dict(detections=hits,replicates=reps,lower_one_sided95=lower,passes=lower>=.8,seconds=time.monotonic()-start,scope='Artificial count perturbation, not a physical cipher cohort.')

def replay(names):
 d=GEN/'full_rebuild';d.mkdir();comparison={}
 for name in names:
  n=2 if name=='development' else 8 if name=='pilot' else 32
  _,ss=stage(name,BASES[name],n,CANDIDATES,d,False);export(ss,name,d)
  files=['packets.jsonl','scores.jsonl','tables.json','final.json','bootstrap.json','report.md']+(['replication_report.md'] if name=='main' else []);comparison[name]={f:(GEN/(name+'_'+f)).read_bytes()==(d/(name+'_'+f)).read_bytes() for f in files}
  assert all(comparison[name].values()),comparison[name]
 save('REPLAY.json',dict(status='PASS',files=comparison));clock('replay checkpoint')

def campaign():
 checkpins();assert read('REHEARSAL.json')['status']=='PASS';assert read('TOY_PHYSICAL.json')['status']=='PASS'
 start=time.monotonic();z,ss=stage('pilot',BASES['pilot'],8,CANDIDATES);z=export(ss,'pilot',GEN);t=comparison(ss,['TC6'])['TC6']['S2_lift'];p=sign_power(t['positive'],t['negative'],t['ties'],alpha=.05/3)
 save('PILOT_POWER.json',dict(sign=t,projected_power=p,passes=p>=.8 and t['positive']>t['negative'],interpretation='Empirical plug-in sign-law projection; not a population guarantee.'))
 clock('artificial sensitivity before');a=sensitivity(ss);save('SENSITIVITY.json',a);clock('artificial sensitivity checkpoint')
 elapsed=time.monotonic()-start;used=clock('pilot checkpoint before forecast');forecast=2*(elapsed*5+30)+1200
 save('FORECAST.json',dict(pilot_all_seconds=elapsed,forecast_seconds=forecast,available_seconds=CAP-used,formula='twice five pilot totals plus 30 seconds then 1200-second delivery reserve'))
 if not a['passes'] or not(p>=.8 and t['positive']>t['negative']):verdict='PILOT_STOP'
 elif forecast>=CAP-used:verdict='RUNTIME_STOP'
 else:
  clock('main before');stage('main',BASES['main'],32,CANDIDATES);main=export(rows(GEN/'main_scores.jsonl'),'main',GEN);save('MAIN_FINAL.json',main);verdict=main['verdict'];clock('main checkpoint')
 save('VERDICT.json',dict(verdict=verdict,pilot_power=p,pilot_sign=t,artificial=a,main='completed' if (OUT/'MAIN_FINAL.json').exists() else 'not run'))
 replay(['development','pilot']+(['main'] if (OUT/'MAIN_FINAL.json').exists() else []))
if __name__=='__main__':campaign()
