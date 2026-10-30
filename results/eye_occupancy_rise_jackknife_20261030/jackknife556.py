#!/usr/bin/env python3
import csv, hashlib, itertools, json, math, pathlib, sys, time
from datetime import datetime, timezone
from scipy.stats import binomtest
P=pathlib.Path('results/eye_occupancy_rise_jackknife_20261030'); G=P/'generated'; G.mkdir(exist_ok=True)
START=time.monotonic(); N=['E1','W1','E2','W2','E3','W3','E4','W4','E5']; LONG=['east1','west1','east2','west2','east3','west3','east4','west4','east5']; CUT=[24,24,24,5,9,5,20,20,20]; BINS=[(1,4),(5,8),(9,16),(17,32),(33,64)]
def clock(stage):
 assert time.monotonic()-START < 7200
 with (G/'clock.jsonl').open('a') as f: f.write(json.dumps(dict(stage=stage,utc=datetime.now(timezone.utc).isoformat(),elapsed=time.monotonic()-START))+'\n')
def canonical(x): return json.dumps(json.loads(json.dumps(x)),sort_keys=True,separators=(',',':'))
def pair(a,b,i,j,mask=None,forced=None):
 d=0
 while d<min(len(a),len(b)) and a[d]==b[d]: d+=1
 if forced is not None: d=forced
 if not 0<d<min(len(a),len(b)) and forced is None: return None
 rows=[]; alive=True
 for k in range(1,65):
  pos=d+k
  if pos>=min(len(a),len(b)): continue
  if mask and (pos in mask[i] or pos in mask[j]): continue
  hit=a[pos]==b[pos]; rows.append([k,int(hit),int(alive),int(alive and hit)])
  if hit: alive=False
 bins=[]
 for lo,hi in BINS:
  rr=[r for r in rows if lo<=r[0]<=hi]
  bins.append({'events':sum(r[1] for r in rr),'opportunities':len(rr),'first':sum(r[3] for r in rr),'risk':sum(r[2] for r in rr)})
 return {'pair':N[i]+'-'+N[j], 'i':i,'j':j,'divergence':d,'type':('E-E' if N[i][0]==N[j][0]=='E' else 'W-W' if N[i][0]==N[j][0]=='W' else 'E-W'),'return_lags':[r[0] for r in rows if r[1]],'bins':bins}
def allpairs(b,mask=None): return [p for i,j in itertools.combinations(range(len(b)),2) if (p:=pair(b[i],b[j],i,j,mask)) is not None]
def summary(ps):
 bins=[{k:sum(p['bins'][z][k] for p in ps) for k in ('events','opportunities','first','risk')} for z in range(5)]
 a,b=bins[:2]; e1,n1,e2,n2=a['events'],a['opportunities'],b['events'],b['opportunities']
 rate1=e1/n1 if n1 else None; rate2=e2/n2 if n2 else None
 return {'bins':bins,'occupancy_ratio':rate2/rate1 if rate1 and rate2 is not None else None,'occupancy_difference':rate2-rate1 if rate1 is not None and rate2 is not None else None,'conditional_binomial_p_two_sided':float(binomtest(e2,e1+e2,n2/(n1+n2)).pvalue) if e1+e2 and n1+n2 else None,'first_hazards':[x['first']/x['risk'] if x['risk'] else None for x in bins[:2]]}
def no_rise(s):
 a,b=s['bins'][:2]; return a['opportunities']>0 and b['opportunities']>0 and b['events']*a['opportunities']<=a['events']*b['opportunities']
def no_rise_fast(ps):
 e1=sum(p['bins'][0]['events'] for p in ps); n1=sum(p['bins'][0]['opportunities'] for p in ps)
 e2=sum(p['bins'][1]['events'] for p in ps); n2=sum(p['bins'][1]['opportunities'] for p in ps)
 return n1>0 and n2>0 and e2*n1<=e1*n2
def analyze(ps):
 full=summary(ps); pairs={p['pair']:summary([q for q in ps if q is not p]) for p in ps}; bodies={n:summary([p for p in ps if i not in (p['i'],p['j'])]) for i,n in enumerate(N)}
 carriers={}
 for typ,items in [('pairs',list(range(len(ps)))),('bodies',list(range(9)))]:
  for size in range(1,len(items)+1):
   found=[]
   for c in itertools.combinations(items,size):
    rem=[p for k,p in enumerate(ps) if (k not in c if typ=='pairs' else not any(i in c for i in (p['i'],p['j'])))]
    if no_rise_fast(rem): found.append([ps[i]['pair'] for i in c] if typ=='pairs' else [N[i] for i in c])
   if found: carriers[typ]=found;break
  else: carriers[typ]=[]
 groups={}
 for p in ps:
  for key in ['opening_'+str(p['divergence']),'side_'+p['type']]:groups.setdefault(key,[]).append(p['pair'])
 return {'full':full,'pairs':ps,'leave_pair_out':pairs,'leave_body_out':bodies,'minimal_carriers':carriers,'groups':{k:{'members':v,'summary':summary([p for p in ps if p['pair'] in v])} for k,v in groups.items()}}
def main(dest):
 clock('stage 1 start'); cache=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane9/results/eye_first_hazard_schema_safe_recount_20261030/generated/projection.json').read_bytes(); assert len(cache)==8165 and hashlib.sha256(cache).hexdigest()=='f1d9db4b9c6799bb8f144a04cd97393dcd6a150eff821bab7104165ae951dc0d'; b=json.loads(cache)
 raw={n:[] for n in LONG}
 with open('data/derived/trigrams.csv',newline='') as f:
  for r in csv.DictReader(f):
   digits=r['digits_base5']; val=sum(int(c)*5**(2-k) for k,c in enumerate(digits)); assert val==int(r['value']); raw[r['message']].append(val)
 raw=[raw[n][1:] for n in LONG]; assert canonical(b)==canonical(raw)
 p=allpairs(b); q=allpairs(raw);assert canonical(p)==canonical(q) and len(p)==36
 s=summary(p); assert [(x['events'],x['opportunities']) for x in s['bins']]==[(4,144),(11,144),(17,288),(34,576),(17,1152)]; assert sum(x['events'] for x in s['bins'][:4])==66 and sum(x['opportunities'] for x in s['bins'][:4])==1152; assert sum(x['events'] for x in s['bins'][:2])==15; assert sum(x['events'] for x in p[0]['bins'][:4])==18; assert [(x['first'],x['risk']) for x in s['bins'][:2]]==[(4,140),(5,124)];clock('stage 1 pass')
 clock('stage 2 start')
 # Expected toy returns: AB 1,3,5; AC 2,3,5; BC 3,4,5, with d=1.
 toy=[[9,0,1,2,3,4,5,6,7,8],[9,1,1,0,3,0,5,0,0,0],[9,2,0,2,3,0,5,1,1,1]]
 t=allpairs(toy); assert [x['return_lags'] for x in t]==[[1,3,5],[2,3,5],[3,4,5]]
 dup=pair(list(range(70)),list(range(70)),0,1,forced=1); assert all(x['events']==x['opportunities'] for x in dup['bins'])
 distinct=pair([0]*70,[1]*70,0,1,forced=1); assert sum(x['events'] for x in distinct['bins'])==0
 drop=summary([x for x in p if x['pair']!='E1-W1']); assert [(x['events'],x['opportunities']) for x in drop['bins']]==[(3,140),(8,140),(12,280),(25,560),(16,1120)]
 controls={'toy_expected':[[1,3,5],[2,3,5],[3,4,5]],'toy_actual':[x['return_lags'] for x in t],'duplicate_expected':'all opportunities return (forced reference fork)','duplicate_bins':dup['bins'],'distinct_expected':0,'distinct_actual':sum(x['events'] for x in distinct['bins']),'drop_expected':[[3,140],[8,140],[12,280],[25,560],[16,1120]],'drop_actual':[[x['events'],x['opportunities']] for x in drop['bins']]};clock('stage 2 pass')
 clock('stages 3 and 4 start'); masks=json.load(open('results/eye_leave_one_message_out_20261029/MASKS.json')); endpoints=masks[0]['original_endpoint_mask']; masks_b=[set(range(c)) for c in CUT]; masks_bc=[masks_b[i]|set(endpoints[str(i)]) for i in range(9)]
 result={'none':analyze(p),'b':analyze(allpairs(b,masks_b)),'bc':analyze(allpairs(b,masks_bc)),'controls':controls,'cache_sha256':hashlib.sha256(cache).hexdigest(),'raw_source':'data/derived/trigrams.csv base-5 digits, first symbol removed','definitions':'original LCP and fixed full-set masks; first observed equality ends risk; conditional binomial split assumes independent events with equal rates, descriptive only'}
 dest.mkdir(parents=True,exist_ok=False); (dest/'results.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');clock('stages 3 and 4 pass');return result
if __name__=='__main__':
 a=main(G/'run'); clock('stage 5 empty rebuild start'); b=main(G/'rebuild'); assert canonical(a)==canonical(b); clock('stage 5 canonical rebuild pass'); (P/'REBUILD.json').write_text(json.dumps({'canonical_json_roundtrip_sorted_equal':True,'run':'generated/run/results.json','rebuild':'generated/rebuild/results.json'},indent=2)+'\n')
