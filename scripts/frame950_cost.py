"""Full remaining-width synthetic pilot; frozen30s cap, one worker."""
from frame950_native import *
from frame950_sources import natural,BIDS
from frame950_parents import standin,structural

def main():
 assert read(R/'EXACTNESS.json')['label']=='PASS';e=Engine();ind=Independent();rows=read(R/'COST_PROGRESS.json')['rows']if(R/'COST_PROGRESS.json').exists()else[]
 for vi,v in enumerate(VARIANTS):
  if v.get('same'):continue
  for ri,rule in enumerate(RULES):
   for j,kind in enumerate(['PLANT','PARENT']):
    ident=f'{v["id"]}_{rule}_{kind}'
    if any(x['id']==ident for x in rows):continue
    clock('stage3_'+ident);seed=950600000+vi*10000+ri*1000+j*100;k=key(seed+1);advance=choices(v)[-1]
    if kind=='PLANT':pt,provenance=natural(BIDS[0],seed,v);ct=ind.run(pt,k,rule,v,advance)[0];extra=dict(plaintext=pt,key=k,advance=advance,provenance=provenance)
    else:
     parent=standin(seed,v);ct,cert=structural(parent,seed+1,v);extra=dict(parent=parent,certificate=cert)
    labels,ls=e.labels(ct,rule,v);write(G/f'pilot/inputs/{ident}.json',dict(ciphertext=ct,labels=labels,rule=rule,variant=v['id'],supplied=[k[0]]));write(G/f'pilot/answers/{ident}.json',extra)
    total=words(27,labels,[k[0]]+[-1]*5);full=words(27,labels,[-1]*6);s=e.search(ct,labels,rule,v,[k[0]]+[-1]*5,cap=30);write(G/f'pilot/outputs/{ident}.json',s)
    # A covered-prefix forecast is a finite rate estimate, never an exhaustive result.
    covered=s['stats']['tested'];projected=(s['seconds']*total/max(1,covered))if s['stats']['capped']else s['seconds'];full_est=projected*full/max(1,total)
    row=dict(id=ident,variant=v['id'],rule=rule,kind=kind,seed=seed,labels=len(labels),supplied_symbols=1,remaining_width=27,words=total,full_unknown_words=full,covered_words=covered,capped=bool(s['stats']['capped']),seconds=s['seconds'],label_seconds=ls['seconds'],supplied_full_forecast_seconds=projected,unknown_full_forecast_seconds=full_est,legal_records=len(s['hits']),input_sha256=sha(G/f'pilot/inputs/{ident}.json'),output_sha256=sha(G/f'pilot/outputs/{ident}.json'))
    if kind=='PLANT':assert any(h['key']==k and h['advance']==list(advance)and h['plaintext']==pt for h in s['hits'])or s['stats']['capped'],'LOST_PILOT_TRUTH'
    rows.append(row);write(R/'COST_PROGRESS.json',dict(rows=rows));print(canon(row),flush=True)
 cells=[];remaining=7200-used() # Current stage not yet charged: subtract its accumulated real duration.
 pilot_spent=sum(x['seconds']+x['label_seconds']for x in rows);remaining-=pilot_spent
 available=max(0,remaining-2400);selected=[]
 for v in VARIANTS:
  for rule in RULES:
   if v.get('same'):cells.append(dict(variant=v['id'],rule=rule,label='MECH_SAME_AS_BASE'));continue
   rr=[x for x in rows if x['variant']==v['id']and x['rule']==rule];assert len(rr)==2
   forecast=max(x['unknown_full_forecast_seconds']for x in rr)*1.5+2;pilotcost=max(x['supplied_full_forecast_seconds']for x in rr);cost=13*forecast
   if pilotcost>900 or forecast>900:label='TOO_BIG'
   elif cost<=available:label='KEPT';available-=cost;selected.append(dict(variant=v['id'],rule=rule,case_cap_seconds=min(900,forecast),forecast_seconds=forecast))
   else:label='INCOMPLETE'
   cells.append(dict(variant=v['id'],rule=rule,label=label,supplied_full_forecast_seconds=pilotcost,unknown_full_forecast_seconds=forecast,gate8_plus_eye5_forecast_seconds=cost,reason='Frozen rank truncation under120 numerical minutes, >=40 minutes reserved for stages4-6.'if label=='INCOMPLETE'else None))
 write(R/'COST.json',dict(rows=rows,cells=cells,selected=selected,remaining_after_pilot_seconds=remaining,unallocated_reserve_seconds=2400+available,forecast='slower plant/parent supplied-symbol rate, actual ratio of complete unknown/supplied rank counts, factor1.5+2sec; finite estimates, not bounds',full_search_definition='All affine labels and all27 values for each unsupplied coordinate, one supplied coordinate in pilot; gates all six unknown.'))
if __name__=='__main__':stage('stage3_cost_pilot',main)
