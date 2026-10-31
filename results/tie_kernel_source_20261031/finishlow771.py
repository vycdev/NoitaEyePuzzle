print('771_FINISH_LOW_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from campaign771 import *
def run():
 clock('low_final_time_decision',delivery=True);folder=G/'report_low';rr=list(stream(folder/'rows.jsonl'));n0=len(rr);cut=load(P/'REPORT_TIME_SHRINK.json');per=(cut['watch']['wall']-load(P/'REPORT_OVERLAP_TIMING.json')['seconds'])/n0;forecast=(1024-n0)*per;remaining=END-time.time();go=remaining>=1.5*forecast+90+240
 save('LOW_FINAL_RESTORATION.json',dict(status='RESTORED'if go else'NOT_RUN_TIME_BOUND',clock_UTC=datetime.datetime.now(datetime.timezone.utc).isoformat(),completed_before=n0,remaining_trials=1024-n0,observed_seconds_per_low_trial=per,forecast_seconds=forecast,safety_multiplier=1.5,validation_reserve_seconds=90,delivery_reserve_seconds=240,hard_remaining_seconds=remaining,rule='Complete the originally frozen report-only allocation if measured throughput plus safety and outstanding validation/delivery fit the unchanged four-hour hard end. No outcome statistic is consulted. Delivery preparation already occurred during numerical work.'))
 if not go:return
 native();save('REPORT_LOW_TABLES_before_final.json',load(P/'REPORT_LOW_TABLES.json'),G/'time_capped_low');sources={(s['trial'],s['law']):s for s in stream(folder/'sources.jsonl')};law='WHOLE_L36_B210';start=time.monotonic()
 with Node()as node,(folder/'sources.jsonl').open('a')as sf,(folder/'packets.jsonl').open('a')as pf,(folder/'rows.jsonl').open('a')as rf:
  for ix in range(n0,1024):
   t=trial(771900000,ix);s=sources.get((t,law))
   if s is None:s=guarded_source(node,law,t,ix);audit_final(s);sf.write(canon(s)+'\n');sf.flush()
   node.call(dict(mode='keys',A=s['A'],trial=t));k=node.call(dict(mode='low',A=s['A'],language=s['language'],trial=t));q=W.packet(s,k,law+'__K0_LOW','report_low');r=measured(q);assert r['doubles']==0;pf.write(canon(q)+'\n');pf.flush();rf.write(canon(r)+'\n');rf.flush();rr.append(r)
   if ix%64==63:clock('low_final_progress',delivery=True,trials=ix+1,seconds=time.monotonic()-start)
 save('REPORT_LOW_TIMING.json',dict(seconds=cut['watch']['wall']+time.monotonic()-start,components={},rows=len(rr),counts=dict(collections.Counter(r['id']for r in rr)),complete=True,planned=1024,restored=True));save('REPORT_LOW_TABLES.json',tables(rr,[],'report_low'));aa={};tt={};lib=engine()
 for q in stream(folder/'packets.jsonl'):
  a,t=count(q,lib)
  for key in [q['id'],q['id']+'/'+q['language']]:
   if key not in aa:aa[key]=np.zeros_like(a);tt[key]=np.zeros_like(t)
   aa[key]+=a;tt[key]+=t
 full={k:summarize(a,tt[k])for k,a in aa.items()};save('kernel_counts.json',full,folder);save('REPORT_LOW_KERNEL_COUNTS.json',dict(role='DESCRIPTIVE',status='DONE',full_path=str((folder/'kernel_counts.json').relative_to(ROOT)),full_sha256=sha(folder/'kernel_counts.json'),groups={k:{f:v[f]for f in ['pooled','lag_spreads','label']}for k,v in full.items()}))
 from validate771 import validate_stage
 v=validate_stage('report_low',[],16);save('REPORT_LOW_FINAL_VALIDATION.json',v);val=load(P/'VALIDATION.json');val['stages']['report_low']=v;save('VALIDATION.json',val);alltables=load(P/'ALL_VERDICT_TABLES_REBUILD.json');alltables['tables']['report_low']=dict(row_count=v['rows'],canonical_hash=v['table_hash']);save('ALL_VERDICT_TABLES_REBUILD.json',alltables);save('REPORT_ONLY_STATUS.json',dict(status='DONE',restored=True,overlap='DONE',overlap_n_per_machine=1024,low_completed=1024,low_planned=1024,low_remaining=0));ms=load(P/'MAIN_STATUS.json');ms['report_only']='DONE_RESTORED';save('MAIN_STATUS.json',ms);save('VALIDATION_CHECKPOINT.json',dict(clock=clock('validation_checkpoint',delivery=True),status='PASS',scope='Initial full validation plus full1024-row LOW continuation/rebuild; all prior primary checks unchanged.'));clock('low_final_checkpoint',delivery=True)
