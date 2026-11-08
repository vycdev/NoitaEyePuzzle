"""Matched power pilot, exposed bilingual rung ladder, and 49-cell probe."""
from pm1196_run import *
def main():
 clock('stage2_start')
 assert read(R/'CONTROLS1196.json')['status']=='PASS'
 oldroot=ROOT.parent/'NoitaEyePuzzle-lane3'
 p=oldroot/'generated/mg1189/inputs/packet_ladder_0.json';ct=read(p)['ct']
 write(G/'inputs/pinned_1189_EN_R.json',dict(ct=ct))
 pilot=batch([(dict(config=config(3),ct=ct,engine=e),300,f'power_1189_EN_{e}')for e in('PM','OLD')])
 write(R/'POWER_PILOT_SEAL1196.json',dict(outputs=pilot,packet=dict(path=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest()),matched_cap=300))
 for o in pilot:check(o,config(3),ct)
 solved=[(o.get('seconds',300),e)for o,e in zip(pilot,('PM','OLD'))if o['status']=='SAT']
 engine=min(solved)[1]if solved else'OLD'
 write(R/'POWER_PILOT1196.json',dict(outputs=pilot,engine=engine,PM_faster=engine=='PM',rule='Choose fastest complete SAT at matched300s; if neither returns a key, preserve OLD. No language or answer score enters engine selection.',historical_1189_EN_seconds=185.079))
 pp={r:[plant(1196200000+100*r+i,r,f'exposed_r{r}_{i}','EN'if i<2 else'FI')for i in range(4)]for r in(3,6)}
 jobs=[];meta=[]
 for rung in('H','C12','G12','R'):
  for r in(3,6):
   for i,p in enumerate(pp[r]):
    a=read(ROOT/p['answer']['path']);s=spec_for(a,rung,engine);tag=f'exposed_{rung}_r{r}_{i}'
    write(G/f'inputs/export_{tag}.json',s);jobs.append((s,300,tag));meta.append(dict(r=r,rung=rung,plant=i,language=p['language'],answer=p['answer'],input=pin(G/f'inputs/export_{tag}.json')))
 write(R/'EXPOSED_INPUT_SEAL1196.json',dict(packets=pp,calls=meta,cap_each=300,engine=engine,all_inputs_exported_before_decode=True))
 outputs=[]
 for j in range(0,len(jobs),2):
  if (dt.datetime.now(dt.timezone.utc)-START).total_seconds()+550>6000:
   outputs.extend([dict(status='UNRUN_STAGE2_TIME_LIMIT')]*(len(jobs)-j));break
  outputs.extend(batch(jobs[j:j+2]));write(R/'EXPOSED_PROGRESS1196.json',dict(outputs=outputs))
 write(R/'EXPOSED_OUTPUT_SEAL1196.json',dict(outputs=outputs,all_sealed_before_reveal=True))
 rows=[]
 for o,m in zip(outputs,meta):
  g=grade(o,read(ROOT/m['answer']['path']));rows.append(m|dict(result=g,output=o.get('output'),engine=engine))
 write(R/'EXPOSED1196.json',dict(rows=rows,engine=engine,cap_each=300))
 # Every capped R gets one1200s retry if its full cap fits Stage2; no cap is shortened.
 retry=[(m,read(ROOT/m['input']['path']))for o,m in zip(outputs,meta)if m['rung']=='R'and o['status']=='CAPPED']
 rr=[]
 for j in range(0,len(retry),2):
  if (dt.datetime.now(dt.timezone.utc)-START).total_seconds()+1450>6000:
   rr.extend([m|dict(result=dict(status='UNRUN_STAGE2_TIME_LIMIT'),blocker='Stage2 100-minute limit cannot admit a full1200s call.')for m,s in retry[j:]]);break
  pair=retry[j:j+2];oo=batch([(s,1200,f"retry_R_r{m['r']}_{m['plant']}")for m,s in pair])
  write(R/f'RETRY_SEAL_{j}1196.json',dict(outputs=oo,sealed_before_reveal=True))
  for o,(m,s)in zip(oo,pair):rr.append(m|dict(result=grade(o,read(ROOT/m['answer']['path'])),output=o.get('output'),engine=engine))
  write(R/'RETRIES1196.json',dict(rows=rr,cap_each=1200))
 write(R/'RETRIES1196.json',dict(rows=rr,cap_each=1200))
 for row in rr:
  if row['result']['status']in('SAT','CAPPED'):next(x for x in rows if x['r']==row['r']and x['rung']=='R'and x['plant']==row['plant'])['retry']=row
 probe_specs=[]
 for i in range(2):
  rng=random.Random(1196600000+i);probe_specs.append(dict(config=config(3),ct=[[rng.randrange(83)for _ in range(49)]],engine='PM'))
 po=batch([(s,120,f'probe49_iid{i}')for i,s in enumerate(probe_specs)])
 write(R/'PROBE49_SEAL1196.json',dict(outputs=po,sealed=True))
 for o,s in zip(po,probe_specs):check(o,config(3),s['ct'])
 certified=all(o['status']=='SAT'and o.get('solved_horizon')==49 for o in po)
 write(R/'PROBE49_1196.json',dict(status='CERTIFIED49'if certified else'NOT_POWERED49',outputs=po,requires_both_controls=True,host=3,engine='PM',cap_each=120,certified_cells=[o.get('solved_horizon',0)for o in po]))
 order=['R','G12','C12','H'];choices=[]
 for r in(3,6):
  counts={h:sum((x.get('retry')or x)['result'].get('gate_success',False)for x in rows if x['r']==r and x['rung']==h)for h in order}
  ls=next((h for h in order if counts[h]==4),None);candidate=ls or next((h for h in order if counts[h]>=3),None)
  choices.append(dict(r=r,Lstar=ls,gate_rung=candidate,counts=counts,marginal_exposed=ls is None))
 eligible=[x for x in choices if x['gate_rung']]
 chosen=min(eligible,key=lambda x:(order.index(x['gate_rung']),x['r']))if eligible else dict(r=3,Lstar=None,gate_rung=None)
 write(R/'SELECTION1196.json',dict(hosts=choices,selected=chosen,engine=engine,probe_certified49=certified,cheapest_order=order,cost_rule='Inherited1192 independent supplied positions: R0, G1212, C1239; H suppliedtau diagnostic fallback. Non-R gates confer no R authorization.',H_is_diagnostic='H supplies all27 tau entries; H gate never authorizes R.'))
 clock('stage2_complete');checkpoint('stage 2 exposed ladder retries and exact49-cell probe')
if __name__=='__main__':main()
