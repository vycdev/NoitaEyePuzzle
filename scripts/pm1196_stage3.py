"""Fresh frozen owner gate; no Eye inputs are opened here."""
from pm1196_run import *
def main():
 clock('stage3_start')
 # Retain monitored wall time when an external cap returned no JSON.
 for name in ('EXPOSED1196.json','RETRIES1196.json'):
  receipt=read(R/name)
  for q in receipt['rows']:
   if q['result'].get('seconds')is None and q['result']['status']=='CAPPED':
    tag=f"exposed_{q['rung']}_r{q['r']}_{q['plant']}"if name.startswith('EXPOSED')else f"retry_R_r{q['r']}_{q['plant']}";q['result']['seconds']=read(R/f'SEAL_{tag}.json')['monitor']['seconds'];q['result']['seconds_source']='own-child monitored wall time; no solver JSON'
  write(R/name,receipt)
 sel=read(R/'SELECTION1196.json');order=read(R/'CHEAPEST_RULE1196.json')['order'];before=sel.copy();hosts=[];ex=read(R/'EXPOSED1196.json')['rows'];retry=read(R/'RETRIES1196.json')['rows']
 for h in sel['hosts']:
  h=h.copy();h['accuracy_counts']=h['counts'];counts={}
  for rung0 in order:
   selected_rows=[next((v for v in retry if v['r']==q['r']and v['plant']==q['plant']and v['result']['status']in('SAT','CAPPED')),q)if rung0=='R'else q for q in ex if q['r']==h['r']and q['rung']==rung0];counts[rung0]=sum(q['result']['status']=='SAT'for q in selected_rows)
  h['counts']=counts;h['Lstar']=next((v for v in order if counts[v]==4),None);h['gate_rung']=h['Lstar']or next((v for v in order if counts[v]>=3),None);h['marginal_exposed']=h['Lstar']is None;hosts.append(h)
 eligible=[h for h in hosts if h['gate_rung']];chosen=min(eligible,key=lambda h:(order.index(h['gate_rung']),h['r']))if eligible else dict(r=3,Lstar=None,gate_rung=None)
 sel.update(hosts=hosts,selected=chosen,cheapest_order=order,rule=pin(R/'CHEAPEST_RULE1196.json'));write(R/'SELECTION1196.json',sel);write(R/'SELECTION_RULE_RECONCILIATION1196.json',dict(original=before,selected=chosen,rule='Reconcile original exposed-driver display order with the pregrading supplied-information rule; no solver call, answer or grade changes.'))
 r=chosen['r'];rung=chosen['gate_rung'];engine=sel['engine']
 if rung is None:
  write(R/'OWNER_GATE1196.json',dict(status='NOT_RUN_NO_EXPOSED_RUNG',rule='No rung SAT >=3of4.',host=r));checkpoint('stage 3 no exposed gate candidate');return
 m=child(['scripts/pm1196_readability.py'],120,'prepare_readability');assert m['reason']=='EXIT'
 cap=600 if rung=='R'and any(x['result']['status']=='SAT'for x in read(R/'RETRIES1196.json')['rows']if x['r']==r)else 300
 if rung!='R':cap=180
 cap=min(cap,max(1,math.floor((8400-(dt.datetime.now(dt.timezone.utc)-START).total_seconds()-60)/4)))
 freeze=dict(host=r,engine=engine,rung=rung,Lstar=chosen['Lstar'],cap_each=cap,binary=pin(G/('pm1196_solver'if engine=='PM'else'pm1196_baseline')),code=[pin(p)for p in sorted((ROOT/'scripts').glob('pm1196_*'))],model=config(r),source=pin(R/'SOURCES1196.json'),input_seeds=list(range(1196400000,1196400004)),null_seeds=list(range(1196450000,1196450004)),languages=['EN','EN','FI','FI'],null_law='Keep eachbody first49 and full glyph histogram; independent tail49+ shuffle.',success_rule='>=3of4 plants >=1007/1027; both planted and returned legal keys reencrypt every one of nine bodies exactly, certifying all residuals. All4nulls complete and no readable text under frozen A27v3. CAPPED/UNRUN nulls fail.3of4 is marginal.',readability=pin(R/'READABILITY1196.json'),separation='Procedural answer/input/output separation under one executor; not independent or OS-enforced.',Eye_bytes_read=False)
 write(R/'DECODER_FREEZE1196.json',freeze);write(R/'GATE_FREEZE1196.json',freeze);checkpoint('DECODER_FREEZE1196 GATE_FREEZE1196 before fresh plants')
 pp=[plant(1196400000+i,r,f'gate_{i}','EN'if i<2 else'FI')for i in range(4)];jobs=[];meta=[]
 for isnull in(False,True):
  for i,p in enumerate(pp):
   a=read(ROOT/p['answer']['path']);s=spec_for(a,rung,engine)
   if isnull:s['ct']=null(s['ct'],1196450000+i)
   tag=f'gate_{i}'+('_null'if isnull else'');jobs.append((s,cap,tag));meta.append(dict(plant=i,isnull=isnull,answer=p['answer'],ct=s['ct']))
 write(R/'GATE_INPUT_SEAL1196.json',dict(packets=pp,inputs=[pin(G/f'inputs/packet_gate_{i}.json')for i in range(4)],all_before_decode=True,freeze=pin(R/'GATE_FREEZE1196.json')))
 oo=[]
 for j in range(0,len(jobs),2):oo.extend(batch(jobs[j:j+2]))
 write(R/'GATE_OUTPUT_SEAL1196.json',dict(outputs=oo,all8sealed_before_reveal=True))
 gs=[null_grade(o,config(r),m['ct'])if m['isnull']else grade(o,read(ROOT/m['answer']['path']))for o,m in zip(oo,meta)]
 count=sum(g.get('gate_success',False)for g in gs[:4]);passed=count>=3 and all(g['success']for g in gs[4:])
 write(R/'OWNER_GATE1196.json',dict(status='PASS'if passed else'FAIL',host=r,rung=rung,Lstar=chosen['Lstar'],engine=engine,cap_each=cap,plant_successes=count,counts=[g['correct']for g in gs[:4]],marginal=passed and count==3,grades=gs,outputs=oo,all8sealed_before_reveal=True,gate_authorizes_R=passed and rung=='R'))
 clock('stage3_complete',passed=passed,counts=[g['correct']for g in gs[:4]]);checkpoint('stage 3 fresh sealed owner gate and exact residual certificates')
if __name__=='__main__':main()
