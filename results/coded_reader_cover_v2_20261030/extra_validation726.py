from common726 import *
import analysis726 as A
def validate(stage):
    clock(stage+'_extra_validation_before');rs={(r['id'],r['trial']):r for r in rows(G/(stage+'_rows.jsonl'))};ts=list(dict.fromkeys(t for _,t in rs))[:16];out=[]
    for p in rows(G/(stage+'_packets.jsonl')):
        if p['trial'] not in ts:continue
        r=rs[p['id'],p['trial']];S=p['S'];gaps={str(g):sum(a==b for seq in S for a,b in zip(seq,seq[g:])) for g in range(2,13)};assert gaps==r['gap_counts']
        events=[]
        for i in range(9):
            for j in range(i+1,9):
                d=next((t for t,(a,b) in enumerate(zip(S[i],S[j])) if a!=b),min(len(S[i]),len(S[j])))
                vv=[(t,S[i][t]==S[j][t]) for t in range(d+1,min(len(S[i]),len(S[j])))]
                for yes,gg in itertools.groupby(vv,key=lambda x:x[1]):
                    gg=list(gg)
                    if yes and len(gg)>=13:events.append(dict(i=i,j=j,start=gg[0][0],end=gg[-1][0]+1,length=len(gg),lag=gg[0][0]-d))
        assert events==r['run_events'] and bool(events)==r['run13']
        mask=[a==b for a,b in zip(S[0],S[1])];want=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13;assert r['exact_mask']==(mask[:49]==want)
        if p['control']:continue
        equal=chance=0;common=other=0
        for i in range(9):
            for j in range(i+1,9):
                d=next(t for t,(a,b) in enumerate(zip(S[i],S[j])) if a!=b)
                for t in range(d+1,min(d+5,len(S[i]),len(S[j]))):
                    if S[i][t]!=S[j][t]:continue
                    if p['pt'][i][t]!=p['pt'][j][t]:chance+=1
                    else:
                        equal+=1
                        if p['pt'][i][d+1:t]==p['pt'][j][d+1:t]:common+=1
                        else:other+=1
        assert equal==p['early_split']['equal_digit_hits'] and chance==p['early_split']['different_digit_hits']
        if p['key']['kind']=='K0' and p['key']['d']==0:
            assert equal==p['early_split']['equal_digit_unmoved_hits'] and common==p['early_split']['equal_digit_common_continuation_unmoved_hits'] and other==p['early_split']['equal_digit_other_history_hits']
        out.append(dict(id=p['id'],trial=p['trial'],equal_digit_hits=equal,different_digit_chance_hits=chance,gap_counts_checked=True,run_positions_checked=True,mask_checked=True))
    receipt=dict(status='PASS',ids=ts,all_packets_gap_run_mask_recounted=True,original_early_split_recounts=out)
    save(stage.upper()+'_EXTRA_VALIDATION.json',receipt);clock(stage+'_extra_validation_checkpoint');return receipt
if __name__=='__main__':validate(sys.argv[1])
