"""Original sixteen half-open full-width shards/rule; serial paired forecasts."""
from a30_speed942_native import *
from a30_speed942_equivalence import Old936

def timing():
 assert read(R/'ENGINE_EQUIVALENCE.json')['label']=='PASS';e=Engine();rows=[];setup=[]
 for rule in RULES:
  root=oldroot(rule);old=Old936(G/'baseline936.dylib')if rule in ('B2','H3')else Engine(G/'baseline939.dylib');plans=[p for p in read(root/'SHARD_PLAN.json')['shards']if p['rule']==rule];assert len(plans)==16
  for index,p in enumerate(plans):
   ip=root/'generated'/p['input'];assert sha(ip)==p['input_sha256'];inp=read(ip);t=time.monotonic();e.init(30,rule);ct,label=e.prepare_packet(inp);preptime=time.monotonic()-t;old.init(30,rule);old.prepare_packet(inp)
   # Same bridge/cache for paired native-engine comparison; historical rates also retained.
   prior=old.search(inp,rule,[-1]*6,p['lo'],p['hi'],cap=30)
   s=e.search(inp,rule,[-1]*6,p['lo'],p['hi'],cap=30);assert not s['stats']['capped']and not prior['stats']['capped'];assert signature(s['hits'])==signature(prior['hits'])
   op=G/f'shards/{rule}_{index:02}.json';write(op,s);rows.append(dict(**p,shard_index=index,result=s,preparation_seconds=preptime,paired_old_seconds=prior['seconds'],paired_speedup=prior['seconds']/s['seconds'],words_per_second=s['stats']['tested']/s['seconds'],output_sha256=sha(op)));write(R/'SHARDS.json',rows)
  clock('stage3_'+rule+'_checkpoint',shards=16)
 fc={}
 for rule in RULES:
  old=read(oldroot(rule)/'FORECAST.json')['forecasts'][rule];ss=[x for x in rows if x['rule']==rule];rates=[x['words_per_second']for x in ss];rate=min(rates)/1.5;P=old['plant_full_words'];N=old['null_full_words'];hours=(4*P+4*N)/rate/7200+.5;eye=(P+4*N)/rate/7200+.5
  fc[rule]=dict(shards=16,rate_min=min(rates),rate_max=max(rates),conservative_rate=rate,plant_full_words=P,null_full_words=N,gate8_two_worker_hours=hours,eye_proxy_hours=eye,old_gate_hours=old['gate8_two_worker_hours'],old_rate_min=old['rate_min'],rate_speedup=min(rates)/old['rate_min'],gate_speedup=old['gate8_two_worker_hours']/hours,aggregate_paired_engine_speedup=sum(x['paired_old_seconds']for x in ss)/sum(x['result']['seconds']for x in ss),extrapolation_not_bound=True,ideal_future_workers=2,setup_seconds=sum(x['preparation_seconds']for x in ss),one_time_setup_separate=True,forecast_source='Same frozen workload maxima and same sixteen rank intervals; slowest final-engine search rate/1.5; one-time packet setup separately charged')
 write(R/'FORECAST.json',dict(forecasts=fc,formula='(4 max plant+4 max null)/(slowest rate/1.5)/7200+0.5h',eye_formula='(P+4N)/(slowest rate/1.5)/7200+0.5h',total_shards=len(rows),search_words=sum(x['result']['stats']['tested']for x in rows),setup_policy='Per-process initialization and packet marshalling separately timed/charged; cached equality check and cold native prefix-index construction included in search samples. This cache also applies to paired baseline.'))
 queue()
def queue():
 fc=read(R/'FORECAST.json')['forecasts'];oldq=read(OLD939/'QUEUE.json');requested=read(R/'LONGJOB_STATUS.json')['h3_requested_or_running'];items=[]
 for job in oldq['items']:
  job=dict(job);job['old_forecast_hours']=job['forecast_hours'];job['engine']='UNCHANGED'
  for rule in RULES:
   if job['name'].startswith('A30 '+rule+' '):
    eligible=fc[rule]['rate_speedup']>=1.5 and not(rule=='H3'and requested)
    job['forecast_hours']=(fc[rule]['eye_proxy_hours']if 'Eye run'in job['name']else fc[rule]['gate8_two_worker_hours'])if eligible else job['old_forecast_hours'];job['engine']='R2_READY'if eligible else'OLD_PACKAGE_KEPT';job['rule']=rule
  items.append(job)
 oldg=sum(x['old_forecast_hours']for x in items if 'legality gate'in x['name']);newg=sum(x['forecast_hours']for x in items if 'legality gate'in x['name']);oldtotal=sum(x['old_forecast_hours']for x in items);newtotal=sum(x['forecast_hours']for x in items);factor=oldg/newg
 label='SPEEDUP_READY'if factor>=3 else'SPEEDUP_PARTIAL'if factor>=1.5 else'NO_SPEEDUP';order=sorted(RULES,key=lambda r:fc[r]['gate8_two_worker_hours']);result=dict(label=label,items=items,old_total_hours=oldtotal,new_total_hours=newtotal,old_total_days=oldtotal/24,new_total_days=newtotal/24,old_A30_gate_hours=oldg,new_A30_gate_hours=newg,A30_gate_forecast_factor=factor,recommended_A30_gate_order=order,prior_queue_state_retained=True,held_a27_jobs_not_regraded=True,h3_already_requested=requested,conditional_eye_proxies=True,remaining_active_job_time='UNKNOWN; unchanged whole historical allowance retained')
 write(R/'QUEUE_R2.json',result)
 lines=['# Re-timed serial planning queue — R2','',f"**{label}**. Remaining A30 gate forecasts fall {factor:.3f}x: {oldg:.6f}h → {newg:.6f}h.",f"Full original queue, including all six conditional Eye proxies and unchanged other-job allowances: {oldtotal:.6f}h ({oldtotal/24:.6f}days) → {newtotal:.6f}h ({newtotal/24:.6f}days).",'', '|Job|Old hours|R2 hours|Engine|','|---|---:|---:|---|']
 for j in items:lines.append(f"|{j['name']}|{j['old_forecast_hours']:.6f}|{j['forecast_hours']:.6f}|{j['engine']}|")
 lines+=['','Lane3 recommendation: finish the active job, then run eligible A30 gates cheapest first: '+', '.join(order)+'. Existing held A27 prerequisites remain held; each conditional Eye run requires that exact rule’s completed independent passing gate. No request is submitted here.','', 'All hours are extrapolations using the unchanged workload maxima and frozen formula, ideal two-worker scaling, not bounds. Actual remaining time of the active job is unknown. The full serial total preserves939’s whole-job allowance and held A27 Eye proxy for an apples-to-apples comparison; it is not a live ETA.']
 (R/'QUEUE_R2.md').write_text('\n'.join(lines)+'\n')
if __name__=='__main__':stage('stage3_timing_forecast',timing)
