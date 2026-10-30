from common726 import *
import analysis726 as A
def run(stage,base,n,arms,null_n,refs=False,status=None):
    clock(stage+'_before');ts=balanced(base,n);order=['K0','P5_BASE',*arms]+(['R_6_3'] if refs else []);deadline=min(START.timestamp()+CAP-RESERVE,time.time()+2400)
    jobs=[dict(id=a,trial=t,stage=stage,null=(a in arms or a in ('P5_BASE','K0')) and i<null_n,deadline=deadline) for i,t in enumerate(ts) for a in order]
    save('generated/'+stage+'_jobs.json',jobs);t0=time.monotonic();node('worker726.cjs',G/(stage+'_jobs.json'),G/(stage+'_packets.jsonl'),timeout=min(2400,clock(stage+'_generate_before')));gen=time.monotonic()-t0
    rs=[];t0=time.monotonic()
    with (G/(stage+'_rows.jsonl')).open('x') as f:
        for i,p in enumerate(rows(G/(stage+'_packets.jsonl'))):
            r=A.score(p);rs.append(r);f.write(json.dumps(r,sort_keys=True,allow_nan=False)+'\n')
            if(i+1)%512==0:clock(stage+'_score_'+str(i+1))
    score=time.monotonic()-t0;z=A.aggregate(rs);v=A.finalize(rs,arms,status);prefix=stage.upper();save(prefix+'_SUMMARY.json',z);save(prefix+'_VERDICTS.json',v);(D/(prefix+'_TABLE.md')).write_text(A.table(z));(D/(prefix+'_VERDICTS.md')).write_text(A.verdict_md(v));save(prefix+'_TIMING.json',dict(n=n,rows=len(rs),generation_seconds=gen,score_seconds=score));clock(stage+'_checkpoint');return rs
if __name__=='__main__':
    stage=sys.argv[1]
    if stage=='physical':run(stage,726020000,16,A.ARMS,16,True)
    elif stage=='pilot':run(stage,726100000,256,A.ARMS,64,True)
    elif stage=='main':
        plan=load(D/'MAIN_STATUS.json');run(stage,726200000,plan['n'],plan['arms'],512,False,plan['power_status'])
