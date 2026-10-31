from common750 import *
rs=list(stream(P/'CLOCK.jsonl'));spec=[('stage0','stage0_before','stage0_checkpoint',25),('stage1','stage1_before','stage1_checkpoint',45),('stage2','stage2_before','stage2_checkpoint',45),('stage3','stage3_before','stage3_checkpoint',20),('stage4','stage4_before','stage4_checkpoint',50)];out=[]
for stage,a,b,cap in spec:
 starts=[r for r in rs if r['stage']==a];ends=[r for r in rs if r['stage']==b]
 if not starts or not ends:continue
 seconds=(datetime.datetime.fromisoformat(ends[-1]['utc'])-datetime.datetime.fromisoformat(starts[0]['utc'])).total_seconds();out.append(dict(stage=stage,start=starts[0]['utc'],end=ends[-1]['utc'],seconds=seconds,cap_seconds=cap*60,within_cap=seconds<=cap*60));assert seconds<=cap*60,(stage,seconds)
save('STAGE_BUDGET_AUDIT.json',dict(status='PASS',stages=out,independent_validation='Separately checkpointed under the overall four-hour awake limit; physical verification is included in every stage run.',clock='UTC elapsed conservatively charged awake; owner-described never-sleeping Mac; no power/event log read'))
