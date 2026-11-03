from naming951_native import *
from naming951_parents import standin,structural
from naming951_sources import natural,BIDS

def main():
 e=Engine();ind=Independent();rows=[];start=time.monotonic()
 for fi,family in enumerate(FAMILIES):
  menu=read(G/f'menu_{family}.json')
  for ri,rule in enumerate(RULES):
   seed=951300000+fi*20000+ri*1000;clock('stage3_cost_'+rule+'_'+family);rng=random.Random(seed);w=key(seed)[:6];n=rng.choice(menu);pt,prov=natural(BIDS[fi%4],seed);plant=ind.encrypt(pt,w,n['map'],rule);parent=standin(seed+1,{});null,cert=structural(parent,seed+2,{})
   rr=[]
   for kind,ct in [('PLANT',plant),('NULL',null)]:
    result=e.search(ct,rule,family,fixed=[w[0]]+[-1]*5,cap=30);path=G/f'cost/{rule}_{family}_{kind}.json';write(path,dict(ciphertext=ct,result=result,answer=dict(word=w,naming=n,plaintext=pt,provenance=prov)if kind=='PLANT'else dict(parent=parent,certificate=cert)))
    covered=result['covered'];ratio=result['fulltotal']/max(1,result['total']);forecast=(result['seconds']*result['fulltotal']/covered*1.5+2)if covered else(1.5*result['seconds']+2 if result['fulltotal']==0 and not result['capped']else None)
    retained=any(h['word']==w and h['parameter']==n['parameter']and h['plaintext']==pt for h in result['hits'])if kind=='PLANT'else None
    if kind=='PLANT'and not result['capped']:assert retained,'FAILED_CONTROL_COST_TRUTH'
    rr.append(dict(kind=kind,seconds=result['seconds'],census_seconds=result['census_seconds'],total=result['total'],fulltotal=result['fulltotal'],covered=covered,unknown_ratio=ratio,unknown_forecast_seconds=forecast,capped=result['capped'],keys=len(result['hits']),planted_retained=retained,output=str(path.relative_to(R)),sha256=sha(path),certificate=cert if kind=='NULL'else None))
   forecasts=[r['unknown_forecast_seconds']for r in rr];forecast=max(forecasts)if all(x is not None for x in forecasts)else None
   rows.append(dict(rule=rule,family=family,label='TOO_BIG'if forecast is None or forecast>900 else'AFFORDABLE',forecast_seconds=forecast,case_cap_seconds=min(900,max(10,math.ceil(forecast)))if forecast is not None else 900,cases=rr));write(R/'COST_PROGRESS.json',dict(rows=rows))
 # Frozen prior truncation, never source outcome-based. Reserve40min for Stages4-5.
 remaining=8400-used()-(time.monotonic()-start);planned=0;selected=[]
 for row in rows:
  row['selected']=False
  if row['label']=='AFFORDABLE':
   estimate=17*row['forecast_seconds']
   if planned+estimate<=remaining-2400:row['selected']=True;planned+=estimate;selected.append(dict(rule=row['rule'],family=row['family'],case_cap_seconds=row['case_cap_seconds'],forecast_seconds=row['forecast_seconds']))
   else:row['label']='INCOMPLETE';row['reason']='Frozen prior truncation at numerical time budget; no gate or Eye authorization'
 write(R/'COST.json',dict(rows=rows,selected=selected,remaining_seconds_at_selection=remaining,reserve_seconds=2400,planned_conservative_seconds=planned,formula='1.5*elapsed*all_unknown_rank_count/actually_covered_supplied_ranks+2; cost includes naming census',ranking='MENU_FREEZE.json',no_eye_access=True))
if __name__=='__main__':stage('stage3_cost',main)
