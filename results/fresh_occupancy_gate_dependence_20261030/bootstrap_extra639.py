import collections,random,json,sys
import run639 as R

def run(stage):
 R.M.clock(stage+'_extended_bootstrap_before'); rows=R.rows(R.G/stage/'rows.jsonl');by={(r['trial'],r['id']):r for r in rows};strata=collections.defaultdict(list)
 for r in rows:
  if r['id']=='K0':strata[(r['language'],str(r['book']['id']))].append(r['trial'])
 rng=random.Random(639400000);out=collections.defaultdict(list);undefined=collections.Counter()
 def add(k,v):
  if v is None:undefined[k]+=1
  else:out[k].append(v)
 for _ in range(2000):
  ts=[rng.choice(g) for g in strata.values() for _ in g]
  for arm in ('K0','LF4_TC6'):
   rr=[by[t,arm] for t in ts];n=len(rr)
   for gate in ('B','A','D','R'):
    v=R.binary_table(rr,'J',gate)
    for metric in ('covariance','conditional_difference','odds_ratio'):add(arm+'/J_vs_'+gate+'/'+metric,v[metric])
   for gate in ('J','R','C'):add(arm+'/'+gate+'_rate',sum(r[gate] for r in rr)/n if n else None)
   for cond in ('all','J'):
    v=rr if cond=='all' else [r for r in rr if r['J']];z=R.stats(v)
    for metric in ('covariance','conditional_D_given_A_difference','odds_ratio'):add(arm+'/AD_'+cond+'/'+metric,z[metric])
  for k in ('J','R','C'):add('paired/'+k,sum(int(by[t,'LF4_TC6'][k])-int(by[t,'K0'][k]) for t in ts)/len(ts) if ts else None)
 obj={}
 for k in sorted(set(out)|set(undefined)):
  a=sorted(out[k]);obj[k]=dict(valid=len(a),undefined=undefined[k],interval95=[a[int(.025*(len(a)-1))],a[int(.975*(len(a)-1))]] if a else None)
 R.save(stage.upper()+'_BOOTSTRAP.json',dict(seed=639400000,replicates=2000,strata={str(k):len(v) for k,v in strata.items()},metrics=obj));R.M.clock(stage+'_extended_bootstrap_checkpoint')
if __name__=='__main__':run(sys.argv[1])
