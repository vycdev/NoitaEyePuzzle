from common705 import *
import analysis705 as A
clock('stage3_before')
arms=load(D/'MENU.json')['arms'];ts=balanced(705100000,128)
jobs=[dict(id=a,trial=t,stage='pilot',null=a in arms and i<32) for i,t in enumerate(ts) for a in ['K0',*arms,'R_6_3']]
save('generated/pilot_jobs.json',jobs);t0=time.monotonic();node('coded705.cjs',G/'pilot_jobs.json',G/'pilot_packets.jsonl',timeout=min(2400,clock('pilot_generate')));generation=time.monotonic()-t0
rs=[];t0=time.monotonic()
for i,p in enumerate(rows(G/'pilot_packets.jsonl')):
    assert p.get('legal',True),(p['id'],p.get('reason'))
    rs.append(A.score(p))
    if (i+1)%128==0:clock('pilot_score_'+str(i+1))
scoring=time.monotonic()-t0
with (G/'pilot_rows.jsonl').open('w') as f:
    for r in rs:f.write(json.dumps(r,sort_keys=True,allow_nan=False)+'\n')
z=A.aggregate(rs);save('PILOT_SUMMARY.json',z);(D/'PILOT_TABLE.md').write_text(A.table(z));kill=A.kills(rs,arms)
alive=[a for a in arms if not kill[a]['kill']];ranking=sorted(alive,key=lambda a:(-z['all'][a]['group_corner']['count'],-z['all'][a]['joint']['count'],ARMS.index(a)))
save('SELECTION.json',dict(kills=kill,ranked=ranking,kept=ranking[:2],status='KILLED' if not alive else 'SELECTED'))
save('PILOT_DESCRIPTIVE_VERDICTS.json',A.finalize(rs,arms,status='KILLED' if not alive else None));(D/'PILOT_VERDICTS.md').write_text(A.verdict_md(load(D/'PILOT_DESCRIPTIVE_VERDICTS.json')))
save('PILOT_CHECKPOINT.json',dict(n=128,EN=64,FI=64,null_n_per_coded_arm=32,arms=arms,generation_seconds=generation,scoring_seconds=scoring,rows=len(rs),status='COMPLETE',files=[pin(G/x) for x in ('pilot_jobs.json','pilot_packets.jsonl','pilot_rows.jsonl')]))
clock('pilot_checkpoint')
# Unscaled repetition source is separate, descriptive, never selected/regraded.
jobs=[dict(id=a,trial=t,stage='unscaled',null=False,unscaled=True) for t in balanced(705120000,16) for a in arms]
save('generated/unscaled_jobs.json',jobs);node('coded705.cjs',G/'unscaled_jobs.json',G/'unscaled_packets.jsonl',timeout=clock('unscaled_generate'))
ur=[A.score(p) for p in rows(G/'unscaled_packets.jsonl') if p.get('legal',True)];uz=A.aggregate(ur);save('UNSCALED_SUMMARY.json',uz);(D/'UNSCALED_TABLE.md').write_text(A.table(uz))
# Requested statistics are retained even for phase/source-barred fixed arms.
sr=[A.score(p) for p in rows(G/'structural_packets.jsonl') if p.get('legal',True)];sz=A.aggregate(sr);save('FIXED_WIDTH_DESCRIPTIVE_SUMMARY.json',sz);(D/'FIXED_WIDTH_TABLE.md').write_text(A.table(sz))
clock('stage3_checkpoint')
