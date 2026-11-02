from b2_repair941_native import *
import random
t=time.monotonic();stage('3_START');assert read(R/'SOUNDNESS.json')['label']=='PASS'
e=provision();rng=random.Random(941100000);packets=read(OLD/'PACKETS.json')['rows']
names=['PLANT_0','PLANT_1','PLANT_2','PLANT_3','PLANT_4','PLANT_5','NULL_0_NONE','NULL_3_NONE','NULL_1_WORD_SALAD','NULL_4_WORD_SALAD','NULL_2_I_ARC','NULL_5_I_ARC','GATE_00_PLANT','GATE_02_PLANT','GATE_01_NONE','GATE_03_WORD_SALAD']
plan=[];inputs={};work=[]
for row in packets:
 if row['case'] not in names:continue
 inp=read(OG/row['path']);labels,_=e.Native().labels(inp['ciphertext'],27);assert len(labels)
 total=e.countwords(27,labels,[-1]*6);work.append(dict(case=row['case'],kind=row['kind'],total_words=total))
 inputs[row['case']]=inp
 # All six keyword symbols remain unknown; only one independent affine/route
 # shard is timed, following926/932's full-width shard convention.
 chosen=labels[rng.randrange(len(labels))].tolist();plan.append(dict(case=row['case'],kind=row['kind'],label=chosen,expected=e.countwords(27,[chosen],[-1]*6)))
write(R/'SHARD_PLAN.json',dict(seed=941100000,shards=plan,fixed=[-1]*6,source='frozen937 packets; no Eye read'))
rows=[]
for mode in ('R_OFF','R_MARGIN'):
 repair=Repair(e,mode)
 for shard in plan:
  assert time.monotonic()-t<1190
  keys,texts,rc=repair.search(inputs[shard['case']]['ciphertext'],[-1]*6,labels=[shard['label']]);assert rc['tested_words']==shard['expected']
  rr=dict(repair=mode,case=shard['case'],label=shard['label'],accepted=len(keys),rate=rc['tested_words']/rc['seconds'],**rc);rows.append(rr);print(canon(rr),flush=True)
off=sum(x['seconds'] for x in rows if x['repair']=='R_OFF');margin=sum(x['seconds'] for x in rows if x['repair']=='R_MARGIN');speedup=off/margin
chosen='R_MARGIN' if speedup>=1.5 else 'R_OFF'
rates={mode:min(x['rate'] for x in rows if x['repair']==mode)/1.5 for mode in ('R_OFF','R_MARGIN')}
# Include exact full-domain workload from the historical918 manifest, without
# opening truth; this is a synthetic input-count receipt only.
historical=read(JOB/'results/small_key_gate/generated/MANIFEST.json')['rows']
plant=max([x['total_words'] for x in historical if x['kind']=='PLANT']+[x['total_words'] for x in work if x['case'].startswith('PLANT') or x['case'] in ('GATE_00_PLANT','GATE_02_PLANT')])
null=max([x['total_words'] for x in historical if x['kind']!='PLANT']+[x['total_words'] for x in work if 'NULL' in x['case'] or x['case'] in ('GATE_01_NONE','GATE_03_WORD_SALAD')])
rate=rates[chosen];gate=(4*plant+5*null)/rate/7200+.5;parent=max(plant,null)/rate/7200+.1;eye5=(5*max(plant,null))/rate/7200+.5
write(R/'FORECAST.json',dict(label='GATE_TOO_BIG' if gate>44 else 'FORECAST_FITS',chosen_repair=chosen,choice_speedup= speedup,required_speedup=1.5,aggregate_seconds=dict(R_OFF=off,R_MARGIN=margin),conservative_rates=rates,slowest_rate_divisor=1.5,rows=rows,synthetic_full_workloads=work,plant_max_words=plant,null_max_words=null,gate9_two_worker_hours=gate,eye_parent_two_worker_hours=parent,eye_with4nulls_two_worker_hours=eye5,eye_workload='synthetic maximum proxy; actual inputs unexamined',forecast_is_bound=False,future_workers=2,overhead_gate_hours=.5))
elapsed=time.monotonic()-t;assert elapsed<=1200;charge('3_fullwidth_32shards_and_forecast',elapsed);stage('3_CHECKPOINT',chosen=chosen,gate_hours=gate,eye5_hours=eye5)
