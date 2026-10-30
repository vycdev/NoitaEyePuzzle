import json,collections,datetime
p='/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030/generated/main/jobs.json'
jobs=json.load(open(p));counts=collections.Counter();selected=[]
for q in jobs:
 t=q['trial'];key=t%9
 if q['id']=='R_6_3' and counts[key]<2:counts[key]+=1;selected.append(t)
 if len(selected)==18:break
assert len(selected)==18 and set(counts.values())=={2}
en=[t for t in selected if t%9<3];fi=[t for t in selected if t%9>=3];seed=en[:4]+fi[:4]
open('results/r63_english_outlier_leverage_redteam_20261030/SELECTION.json','w').write(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'pilot_trials':selected,'seed_trials':seed,'method':'first two original job-order trials per residue, seed first four EN and FI; selected without looking at packet scores'},indent=2)+'\n')
print(selected,seed)
