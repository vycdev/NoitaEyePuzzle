print('784_NULL_CORNERS_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from validate784 import *
done=[];counts=Counter()
for stage in ['pilot','main','forms']:
    for slot in [0,1]:
        folder=G/stage/f'part{slot}';chosen={}
        for line in (folder/'rows.jsonl').open():
            r=json.loads(line)
            if r['control'] and r['CMm5']:chosen[r['trial'],r['id']]=r
        counts[stage]+=len(chosen)
        if not chosen:continue
        for line in (folder/'packets.jsonl').open():
            q=json.loads(line);k=q['trial'],q['id']
            if k in chosen:
                recount(q,chosen[k],True);done.append({'stage':stage,'slot':slot,'trial':k[0],'id':k[1],'object_hash':digest(q)})
        assert sum(d['stage']==stage and d['slot']==slot for d in done)==len(chosen)
write(D/'NULL_CORNER_RECOUNT.json',{'utc':utc(),'passed':True,'observed_null_CMm5_by_stage':dict(counts),'every_observed_corner_recounted':True,'receipts':done,'no_zero_population_rate_claim':True})
checkpoint('null_corners',counts=dict(counts))
