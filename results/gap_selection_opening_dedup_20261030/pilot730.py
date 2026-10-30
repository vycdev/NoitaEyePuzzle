import run730 as R, json,time,collections
start=time.monotonic(); details=[]
for cohort,base,path in [('644',R.A,'generated/main/packets.jsonl'),('703',R.B,'generated/main_packets.jsonl')]:
 seen=set();books=set();roles=collections.Counter();t=time.monotonic();n=0
 with open(base/path) as f:
  for line in f:
   p=json.loads(line);trial=p['trial']
   if trial not in seen:
    if len(seen)==18:break
    seen.add(trial)
   if p['id'] not in ('R_6_3','R_6_3_NULL','WF11','WF11_NULL','K0','K0_NULL'):continue
   a,b=R.check(p['S']);roles[p['id']]+=1;books.add(str(p['book']['id']));n+=1
 elapsed=time.monotonic()-t
 details.append({'cohort':cohort,'blocks':len(seen),'books':sorted(books),'roles':dict(roles),'packets':n,'elapsed':elapsed,'forecast_packet_seconds':elapsed/n*(12288 if cohort=='644' else 2560)})
forecast=sum(x['forecast_packet_seconds'] for x in details)+240
available=10800-(time.time()-1793368666)
assert 2*forecast+1200<available,(forecast,available)
R.dump('PILOT.json',{'details':details,'component_forecast_seconds':{'counter_recount':forecast-240,'resampling_and_validation_allowance':240},'twice_forecast_plus_delivery_seconds':2*forecast+1200,'available_seconds':available,'criterion':'pass','scope':'18 distinct source blocks per cohort, all present selected roles and reconstructed opening reductions'})
print(details,flush=True)
