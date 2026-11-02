"""Frozen validation driver. Never loads actual Eye input or other lane outputs."""
from runtime897 import *
import runtime897 as R
from features897 import census,outcomes,bins_from_slots
from forecast897 import predict,serializable,summarize,grade
import recount897 as RC

PILOT_PLANS=['REAL','T1','T7','RUN_F','TA_C1_SCATTER_W32_q5']
MAIN_PLANS=PILOT_PLANS+['SUM_F']
READS=set()
def guard(event,args):
 if event!='open' or not isinstance(args[0],(str,bytes,Path)):return
 path=os.fsdecode(args[0])
 if '/scratch/'in path or '/record_window_20261102/'in path or any(s in path for s in ['EYE_REPEAT_MAP.json','PASSAGE_POSITIONS.json','/eye_return_ties_20261030/SITES.json','/data/derived/messages.json']):
  raise PermissionError('forbidden actual-input/other-lane read '+path)
 if path.endswith('books.json') or ('k0_redteam_dose_20261102/generated/'in path and path.endswith('.json')):READS.add(path)

def frozen(kernels):
 paths=['PREDICTION.md','KERNEL2.md','PROTOCOL.md','kernel897.py','features897.py','forecast897.py','recount897.py','runtime897.py','study897.py','KERNELS2.json']
 f=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files={s:sha(D/s)for s in paths},key_probe_encryption_precedes_validation=True,
        Eye_exposed=['summary card','lag bins','depth4 threshold','opening/body framing','REAL/881 inherited sites','stage1 posthoc features'])
 write(D/'FREEZE.json',f);checkpoint('stage2_freeze_complete',kernel_sha=f['files']['KERNELS2.json']);return f['files']['KERNELS2.json']

def forecasts(ss,m,kernels,kh,tag,scale=1.,blind=False):
 return [serializable(predict(R.machine_text(s,m),22 if m.endswith('A22')else s['A'],m,kernels,kh,f'{tag}|{i}',scale,blind))for i,s in enumerate(ss)]

def observe(s,m,plan,i,pred,trial):
 A=22 if m.endswith('A22')else s['A'];pt=R.machine_text(s,m);k=R.key(trial,A,m)
 S=R.cipher(pt,k,audit=i<16);en=time.monotonic_ns();b=R.ties(S);pid=f'{plan}|{m}|{trial}|{i}'
 row=dict(bins=b,S2=sum(b[:4]),LATE5=late(b),CMm5='NOT_MEASURED_GRAPH_NOT_IDENTIFIABLE')
 return dict(pt=pt,S=S,key=k,forecast=pred,encrypted_ns=en,packet_id=pid,body_packet_ids=[pid]*9,
             plan=plan,machine=m,index=i,language=s['language'],row=row)

def validate(p,kh):
 q=p['forecast']
 assert q['inputs']==['text_only_history_census','alphabet','frozen_K2','source_hash','simulation_seed'],'FORECAST_READS_MEASURED'
 assert q['kernel_hash']==kh,'KERNEL_CHANGED'
 assert q['source_hash']==digest(p['pt']),'SOURCE_CHANGED'
 assert q['sealed_ns']<p['encrypted_ns'],'FORECAST_NOT_SEALED'
 assert p['body_packet_ids']==[p['packet_id']]*9,'CROSS_PACKET_TIES'
 x,b=RC.independent(p['pt'],p['S'],TREE)
 assert q['census_hash']==digest(x),'DEPTH_OR_HISTORY_CENSUS'
 assert p['row']['bins']==b and p['row']['S2']==sum(b[:4]),'LAG_BIN_OR_TIE_COUNT'
 assert p['row']['LATE5']==late(b),'LATE5_CLAUSES'
 assert R.cipher(p['pt'],p['key'])==p['S'],'PHYSICAL_BINDING'
 return True

def final_path(packets,kh,cell_forecast=None):
 try:
  for p in packets:validate(p,kh)
  if cell_forecast is not None:
   g=grade(cell_forecast,[p['row']for p in packets]);assert g['passes'],'FORECAST_CRITERION:'+','.join(g['failures'])
 except (AssertionError,ValueError,KeyError,IndexError)as e:return dict(label='FAILED_CONTROL',reason=str(e))
 return dict(label='CONTROLS_OK')

def historical_report(kernels):
 ss=[R.source('REAL',897251000+i,i)for i in range(128)];xs=[census(s['pt'],TREE)for s in ss]
 old=read(ROOT/'results/threaded_ancestry_20261102/YIELD.json')['counts'];out={}
 for m in ('I_ARC','K_N1'):
  totals=np.zeros((5,6,2),float)
  for s,x in zip(ss,xs):
   model=kernels['machines'][m][str(s['A'])];ix=__import__('kernel897').ids(x);z=np.array(model['beta'])[ix].sum(axis=1);b=x[:,12]*2+(x[:,1]>=4)
   p=__import__('scipy.special',fromlist=['expit']).expit(z[None,:]+np.array(model['offsets'])[:,b]).mean(axis=0)
   for bi in range(5):
    for d in range(6):
     use=(x[:,12]==bi)&(np.minimum(x[:,1],5)==d);totals[bi,d]+=[float(p[use].sum()),int(use.sum())]
  rows=[];base=np.array(old[m+'__REAL'])
  for b in range(5):
   for d in range(6):
    j,N=map(int,base[b,d]);k,n=totals[b,d]
    if N<200 or not n:continue
    pp=(j+k)/(N+n);sd=math.sqrt(pp*(1-pp)*(1/N+1/n));pv=float(2*norm.sf(abs(j/N-k/n)/sd))if sd else 1.
    rows.append(dict(bin=b+1,depth=d,forecast_expected=float(k),census_slots=int(n),old=[j,N],p=pv,agrees=pv>.01))
  out[m]=dict(agree=sum(r['agrees']for r in rows),cells=len(rows),previous895=22 if m=='I_ARC'else 21,rows=rows)
 write(G/'historical_REAL_texts.json',ss)
 return dict(report_only=True,forecast_uncertainty_not_in_z_test=True,method='text-census expected counts versus885 table, pooled two-proportion z',machines=out)

def controls(kernels,kh):
 checkpoint('stage3_controls_before')
 ss=[R.source('T7',897301000+i,i)for i in range(128)]
 right=forecasts(ss,'I_ARC',kernels,kh,'897|repair1|control|right');blind=forecasts(ss,'I_ARC',kernels,kh,'897|repair1|control|blind',blind=True)
 fr=summarize(right,tag='897|repair1|control|right');fb=summarize(blind,tag='897|repair1|control|blind')
 write(G/'control_forecasts.json',dict(right=right,blind=blind,right_summary=fr,blind_summary=fb))
 checkpoint('stage3_forecasts_sealed',hash=sha(G/'control_forecasts.json'))
 packets=[]
 with(G/'control_packets.jsonl').open('w')as f:
  for i,s in enumerate(ss):
   p=observe(s,'I_ARC','CONTROL_T7',i,right[i],897201000+i);packets.append(p);f.write(canon(p)+'\n')
 p=packets[0];assert final_path([p],kh)['label']=='CONTROLS_OK'
 faults={}
 for name in ['cross_packet_ties','depth_cap3','forecast_reads_measured_packet','lag_bin_off_by_one']:
  q=copy.deepcopy(p)
  if name=='cross_packet_ties':
   q['S'][0]=packets[1]['S'][0][:];q['body_packet_ids'][0]=packets[1]['packet_id'];b=R.ties(q['S']);q['row']=dict(bins=b,S2=sum(b[:4]),LATE5=late(b))
  elif name=='depth_cap3':
   pred=serializable(predict(q['pt'],q['forecast']['A'],'I_ARC',kernels,kh,'897|repair1|cap3',cap=3));pred['sealed_ns']=p['forecast']['sealed_ns'];q['forecast']=pred
  elif name=='forecast_reads_measured_packet':q['forecast']['inputs'].append('measured_ciphertext');q['forecast']['bins_mean']=q['row']['bins'][:]
  else:
   b=R.ties(q['S'],1);q['row']=dict(bins=b,S2=sum(b[:4]),LATE5=late(b))
  faults[name]=final_path([q],kh)
 faults['history_blind']=final_path(packets,kh,fb)
 gr=grade(fr,[p['row']for p in packets]);gb=grade(fb,[p['row']for p in packets])
 out=dict(passed=all(v['label']=='FAILED_CONTROL'for v in faults.values()),roundtrip_messages=kernels['roundtrip_messages'],
          faults=faults,baseline=final_path([p],kh),fresh_T7=dict(right=gr,history_blind=gb),historical_reproduction=historical_report(kernels))
 write(D/'CONTROLS.json',out);checkpoint('stage3_controls_complete',passed=out['passed'],faults=faults,T7_right=gr['passes'])
 return out

def pilot(kernels,kh):
 checkpoint('stage4_pilot_before')
 sources={plan:[R.source(plan,897401000+pi*100000+i,i)for i in range(128)]for pi,plan in enumerate(PILOT_PLANS)}
 fs={};summaries={}
 for plan,ss in sources.items():
  fs[plan]={};summaries[plan]={}
  for m in ('I_ARC','K_N1','K0P'):
   fs[plan][m]=forecasts(ss,m,kernels,kh,f'897|repair1|pilot|{plan}|{m}');summaries[plan][m]=summarize(fs[plan][m],tag=f'897|repair1|pilot|{plan}|{m}')
  for s in (.8,.7,.6):
   tag=f'scaled_{s}';fs[plan][tag]=forecasts(ss,'I_ARC',kernels,kh,f'897|repair1|pilot|{plan}|{tag}',scale=s);summaries[plan][tag]=summarize(fs[plan][tag],tag=f'897|repair1|pilot|{plan}|{tag}')
  checkpoint('stage4_plan_forecast_complete',plan=plan)
 candidates={}
 for s in (.8,.7,.6):
  rows=[]
  for plan in PILOT_PLANS:
   r=summaries[plan]['I_ARC'];w=summaries[plan][f'scaled_{s}'];lo,hi=r['LATE5_99'];outside=not lo<=w['forecast_LATE5_median']<=hi
   rows.append(dict(plan=plan,right99=[lo,hi],wrong_median=w['forecast_LATE5_median'],wrong99=w['LATE5_99'],outside=outside,
                    disjoint99=w['LATE5_99'][1]<lo or w['LATE5_99'][0]>hi))
  candidates[str(s)]=dict(outside_count=sum(r['outside']for r in rows),rows=rows)
 chosen=next((s for s in (.8,.7,.6)if candidates[str(s)]['outside_count']>=3),None)
 write(G/'pilot_sources.json',sources);write(G/'pilot_forecasts.json',fs)
 write(D/'FORECAST.json',dict(sealed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),sealed_before_pilot_encryption=True,kernel_sha=kh,
                             forecasts_sha=sha(G/'pilot_forecasts.json'),sources_sha=sha(G/'pilot_sources.json'),summaries=summaries,chosen_s=chosen))
 checkpoint('stage4_all_forecasts_sealed',chosen_s=chosen,forecasts_sha=sha(G/'pilot_forecasts.json'))
 out=dict(chosen_s=chosen,candidates=candidates,forecasts=summaries)
 if chosen is None:
  out.update(label='UNPOWERED',passed=False,encrypted_packets=0,reason='No permitted scale has forecast median outside right99 on>=3 plans')
  write(D/'POWER.json',out);checkpoint('stage4_complete',label='UNPOWERED',encrypted_packets=0);return out
 groups={}
 with(G/'pilot_packets.jsonl').open('w')as f:
  for pi,(plan,ss)in enumerate(sources.items()):
   packets=[]
   for i,s in enumerate(ss):
    p=observe(s,'I_ARC',plan,i,fs[plan]['I_ARC'][i],897401000+pi*10000+i);packets.append(p);f.write(canon(p)+'\n')
    if i<16:validate(p,kh)
   groups[plan]={name:grade(fc,[p['row']for p in packets])for name,fc in summaries[plan].items()}
   checkpoint('stage4_pilot_cell_complete',plan=plan,results={m:dict(passes=g['passes'],failures=g['failures'],S2=g['measured_median_S2'],late=g['measured_LATE5'])for m,g in groups[plan].items()})
 right=sum(g['I_ARC']['passes']for g in groups.values());wrong={m:sum(not g[m]['passes']for g in groups.values())for m in ('K0P',f'scaled_{chosen}')}
 enough=right>=4 and groups['T7']['I_ARC']['passes'];powered=enough and all(v>=3 for v in wrong.values())
 out.update(label='PILOT_PASSES'if powered else'HISTORY_NOT_ENOUGH'if not enough else'UNPOWERED',passed=powered,
            encrypted_packets=640,right_passes=right,wrong_failures=wrong,cells=groups)
 write(D/'POWER.json',out);checkpoint('stage4_complete',label=out['label'],right_passes=right,wrong_failures=wrong)
 return out

def main_transfer(kernels,kh):
 checkpoint('stage5_transfer_before');R.bases(1024,897500000,'main_keys');groups={};budgets={}
 with(G/'main_packets.jsonl').open('w')as pf,(G/'main_forecasts.jsonl').open('w')as ff:
  for pi,plan in enumerate(MAIN_PLANS):
   shared=[R.source(plan,897600000+pi*100000+i,i)for i in range(1024 if pi<3 else 512)]
   fi=None
   for m in MACHINES:
    n=1024 if pi<3 and m in ('I_ARC','K_N1')else 512
    if m.endswith('A22'):
     if fi is None:fi=[R.source(plan,898300000+pi*100000+i,2*i+1)for i in range(512)]
     ss=fi
    else:ss=shared[:n]
    cell=plan+'__'+m;pred=forecasts(ss,m,kernels,kh,'897|repair1|main|'+cell);fc=summarize(pred,tag='897|repair1|main|'+cell)
    for q in pred:ff.write(canon(dict(cell=cell,forecast=q))+'\n')
    ff.flush();os.fsync(ff.fileno());checkpoint('stage5_cell_forecast_sealed',cell=cell,n=n,forecast=fc)
    rows=[];bs=[]
    for i,s in enumerate(ss):
     ki=(2*(i%256)+1)if m.endswith('A22')else i;p=observe(s,m,plan,i,pred[i],897500000+ki);pf.write(canon(p)+'\n');rows.append(p['row']);bs.append(pred[i]['deep_budget'])
     if i<16:validate(p,kh)
    groups[cell]=grade(fc,rows);budgets[cell]=dict(mean=np.mean(bs,axis=0).tolist(),central80=np.quantile(bs,[.1,.9],axis=0).T.tolist())
    write(D/'TRANSFER.json',dict(partial=True,cells=groups));checkpoint('stage5_cell_complete',cell=cell,result=groups[cell])
 shares={m:dict(passed=sum(g['passes']for c,g in groups.items()if c.endswith('__'+m)),total=6)for m in MACHINES}
 qualifies={m:shares[m]['passed']>=5 and groups['T7__'+m]['passes']for m in ('I_ARC','K_N1')}
 label='KERNEL2_TRANSFERS'if all(qualifies.values())else'KERNEL2_PARTIAL'if any(qualifies.values())or all(shares[m]['passed']==4 for m in qualifies)else'HISTORY_NOT_ENOUGH'
 write(D/'TRANSFER.json',dict(label=label,partial=False,shares=shares,cells=groups));write(G/'main_budgets.json',budgets)
 checkpoint('stage5_transfer_complete',label=label,shares=shares)
 return label,groups,budgets

def recheck(kernels):
 checkpoint('independent_recheck_before');counts=collections.Counter();history=0;scalars=0
 for filename in ('control_packets.jsonl','pilot_packets.jsonl','main_packets.jsonl'):
  path=G/filename
  if not path.exists():continue
  for line in path.open():
   p=json.loads(line);cell=filename+'|'+p['plan']+'|'+p['machine']
   if counts[cell]>=16:continue
   x,b=RC.independent(p['pt'],p['S'],TREE);assert b==p['row']['bins'] and sum(b[:4])==p['row']['S2'];assert p['forecast']['census_hash']==digest(x)
   counts[cell]+=1;scalars+=5
   if history<32:assert np.array_equal(np.array(x),census(p['pt'],TREE));history+=1
 rb=RC.rebuild_machine(G,kernels['machines']['I_ARC'])
 result=dict(passed=True,packets=dict(counts),tie_bin_scalars=scalars,history_packets=history,kernel_rebuild=rb,
             independence='same author; separately written literal counter, feature encoder, likelihood, refit and copula rebuild; shared framing and saved serialization')
 write(D/'RECHECK.json',result);checkpoint('independent_recheck_complete',packets=sum(counts.values()),history_packets=history,probes=rb['raw_probes'])

def finish(label,reason):
 if not(D/'TRANSFER.json').exists():write(D/'TRANSFER.json',dict(label=label,not_run=True,reason=reason,shares={m:dict(passed=None,total=None,status='NOT_RUN')for m in MACHINES}))
 if not(D/'REQUIREMENT.json').exists():write(D/'REQUIREMENT.json',dict(label='NOT_EVALUATED',reason=reason,machines={m:dict(status='NOT_EVALUATED',aligned_budget_per_bin=None,REAL80=None)for m in MACHINES}))
 if not(D/'INVERSION_CHECK.json').exists():write(D/'INVERSION_CHECK.json',dict(label='NOT_EVALUATED',reason=reason,encrypted_packets=0))
 if not(D/'FORECAST.json').exists():write(D/'FORECAST.json',dict(pilot='NOT_RUN',reason=reason))
 for p in sorted(READS):
  if Path(p).exists():R.PINS[p]=sha(p)
 write(D/'INPUT_PINS.json',R.PINS);write(D/'FINAL.json',dict(label=label,reason=reason,Eye_fit=False,readable_unknown_text=False,weights_changed=False,recovery_gate_credit=False))

def run():
 sys.addaudithook(guard);checkpoint('validation_before');R.setup();kernels=read(D/'KERNELS2.json');kh=frozen(kernels)
 c=controls(kernels,kh)
 if not c['passed']:
  label='FAILED_CONTROL';write(D/'POWER.json',dict(label=label,not_run=True,reason='persisting control failure'));reason='stage3 control rule forbids pilot/main/inversion'
 else:
  p=pilot(kernels,kh);label=p['label'];reason='stage4 binding power/accuracy stop'
  if p['passed']:
   label,groups,budgets=main_transfer(kernels,kh)
   # Physical inverse construction is a separate stage, reached only after
   # validated transfer; its own implementation will be frozen before inversion.
   raise RuntimeError('STAGE6_REQUIRED: transfer passed; continue physical inverse stage before closeout')
 finish(label,reason);recheck(kernels);checkpoint('research_complete',label=label)
if __name__=='__main__':run()
