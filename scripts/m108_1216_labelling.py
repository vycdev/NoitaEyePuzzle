"""Complete the inherited labelling-invariant physical witness threshold.

The first prospective existence checker omitted chi83<=180 although it reported
the value. Preserve those receipts; this separate stronger qualification never
changes a host, language panel, root, pilot, solver or owner-gate output.
"""
from m108_1216_stage2 import source_geometry,physical_metrics
from m108_1216_engine import independent
from m108_1216_models import *
def build(d,seconds):
 tick=time.monotonic();rng=random.Random(1216377000+d['index']);cc,neq=source_geometry();roots=sorted(set(sum(cc,[])));adj={x:set() for x in roots}
 for x,y in neq:adj[x].add(y);adj[y].add(x)
 old=read(R/'ADMISSION1216.json')['rows'][d['index']]['physical'];v={}
 if old['status']=='WITNESS':
  a=read(ROOT/old['artifact']['path']);key,sigma=a['key'],a['sigma']
  for b,row in enumerate(cc):
   for t,x in enumerate(row):v[x]=a['plaintext'][b][t]
 else:
  key,sigma=draw(1216378000+d['index'],d)
  for x in roots:v[x]=rng.choice([a for a in range(27) if all(v.get(y)!=a for y in adj[x])])
 def evaluate():
  pt=[[v[x] for x in r] for r in cc];ct=encode(d,key,sigma,pt);bad=[];freq=collections.Counter(sum(ct,[]));high=[]
  for b,row in enumerate(ct):
   for t,g in enumerate(row):
    if t and g==row[t-1]:bad.extend([cc[b][t],cc[b][t-1]])
    if freq[g]>13:high.append(cc[b][t])
  chi=83/1027*sum(n*n for n in freq.values())-1027
  score=20*len(bad)+max(0,chi-180)+20*(83-len(freq))+5*sum(max(0,n-35) for n in freq.values())
  return score,bad,high,pt,ct,chi
 cur=evaluate();steps=0;best=cur[0]
 while time.monotonic()-tick<seconds:
  if cur[0]<1e-9:
   metrics=physical_metrics(cur[4]);assert metrics['chi83']<=180+1e-9 and metrics['max_count']<=35 and metrics['labels']==83 and metrics['no_doubles'] and metrics['forks'] and metrics['mask'] and metrics['isomorphs']==18
   assert independent(d,key,sigma,cur[3])==cur[4];p=G/f'answers/strict_witness_{d["name"]}.json';write(p,dict(host=d,key=key,sigma=sigma,plaintext=cur[3],ciphertext=cur[4]));return dict(name=d['name'],status='PASS',seconds=time.monotonic()-tick,steps=steps,metrics=metrics,artifact=pin(p),independent_reencryption=True)
  x=rng.choice(cur[1] or cur[2] or roots);oldv=v[x];allowed=[a for a in range(27) if a!=oldv and all(v[y]!=a for y in adj[x])];v[x]=rng.choice(allowed);nxt=evaluate();temp=.5+5*(1-(steps%800)/800)
  if nxt[0]<=cur[0] or rng.random()<math.exp(max(-100,(cur[0]-nxt[0])/temp)):cur=nxt
  else:v[x]=oldv
  steps+=1;best=min(best,cur[0])
 return dict(name=d['name'],status='UNKNOWN_CONSTRUCTION_CAP',seconds=time.monotonic()-tick,steps=steps,best_score=best,remaining_score=cur[0],last_chi=cur[5])
def main():
 if sys.argv[1]=='freeze':
  dump('STRICT_LABELLING_PROTOCOL1216',dict(utc=utc(),reason='Correct omitted inheritedchi83<=180 threshold, preserving initial prospective witnesses and all original receipts',criteria='Full1027cells;all83;nodoubles;chi83<=180;maxcount<=35;36exactforks;49mask;18copiedisomorphs;independentC++reencryption',seed_base=1216377000,budget_seconds_admitted=60,budget_seconds_other=20,priority='Six provisionally admitted hosts first, then other10; no model/source-panel/root/pilot/gate regrading',Eye_exposure_qualification='Already-disclosed roots preceded this completion of the physical threshold; no fresh gate or exact Eye decode has run. No held-out claim.',initial_checker=pin(ROOT/'scripts/m108_1216_stage2.py'),implementation=pin(ROOT/'scripts/m108_1216_labelling.py')))
  checkpoint('strict physical screen correction freeze before fresh witness construction');return
 clock('strict_labelling_start');ads=read(R/'ADMISSION1216.json');names=ads['admitted'];ds=sorted(read(R/'HOSTS1216.json')['hosts'],key=lambda d:(d['name'] not in names,d['index']));rows=[]
 for d in ds:
  clock('strict_labelling:'+d['name']);r=build(d,60 if d['name'] in names else 20);rows.append(r);dump('STRICT_LABELLING1216',dict(utc=utc(),rows=rows,all_provisional_admitted_pass=all(next((x['status']=='PASS' for x in rows if x['name']==n),False) for n in names),provisional_admitted=names));print('STRICT',d['name'],r['status'],r.get('metrics',{}).get('chi83'),flush=True)
 clock('strict_labelling_complete');checkpoint('complete inherited chi-square labelling-invariant witness audit')
if __name__=='__main__':main()
