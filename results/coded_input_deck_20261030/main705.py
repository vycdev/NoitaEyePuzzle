from common705 import *
import analysis705 as A
clock('stage4_before')
plan=load(D/'MAIN_STATUS.json')
if plan['status']!='PLANNED':
    clock('stage4_rule_stop_checkpoint');raise SystemExit()
n=plan['n'];arms=plan['arms'];ts=balanced(705200000,n);jobs=[dict(id=a,trial=t,stage='main',null=a in arms and i<256) for i,t in enumerate(ts) for a in ['K0',*arms]]
save('generated/main_jobs.json',jobs);seal('PRE_MAIN_SEAL.json');t0=time.monotonic();node('coded705.cjs',G/'main_jobs.json',G/'main_packets.jsonl',timeout=min(3600,clock('main_generate')));gen=time.monotonic()-t0
rs=[];t0=time.monotonic()
for i,p in enumerate(rows(G/'main_packets.jsonl')):
    assert p.get('legal',True),(p['id'],p.get('reason'))
    rs.append(A.score(p))
    if(i+1)%512==0:clock('main_score_'+str(i+1))
with (G/'main_rows.jsonl').open('w') as f:
    for r in rs:f.write(json.dumps(r,sort_keys=True,allow_nan=False)+'\n')
z=A.aggregate(rs);v=A.finalize(rs,arms,'UNPOWERED_COHORT' if load(D/'POWER.json')['status']=='UNPOWERED_COHORT' else None)
save('MAIN_SUMMARY.json',z);save('MAIN_VERDICTS.json',v);(D/'MAIN_TABLE.md').write_text(A.table(z));(D/'MAIN_VERDICTS.md').write_text(A.verdict_md(v))
save('MAIN_STATUS.json',dict(status='COMPLETE',n=n,EN=n//2,FI=n//2,arms=arms,null_n=256,generation_seconds=gen,scoring_seconds=time.monotonic()-t0,rows=len(rs),files=[pin(G/x) for x in ('main_jobs.json','main_packets.jsonl','main_rows.jsonl')]))
clock('stage4_checkpoint')
