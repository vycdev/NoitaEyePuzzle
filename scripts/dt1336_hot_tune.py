"""Positive-control-only overlap repair before any counted calls or25% search."""
from dt1336_run import *
priority();clock('hot_tuning_before')
prior=read(R/'FREEZE.json');dump('INITIAL_FREEZE_SUPERSEDED',prior)
trials=[]
for base in (64.,128.):
    spec=[(T,base)for T in(6,10,16,25,40,64,136)]
    temp=base/2
    while temp>.4:spec.append((136,temp));temp/=2
    spec.append((136,.4));ladder(G/'A.ladder',spec)
    receipts=batch([(f'hot{int(base)}_{seed}',runargs(f'en50_{seed}','A',120000,1336064))for seed in(1309001,1309002)],180)
    stats=[read(G/'outputs'/f'en50_{seed}_A.stats')for seed in(1309001,1309002)]
    rates=[sum(s['levels'][j]['swap_accepts']for s in stats)/max(1,sum(s['levels'][j]['swap_tries']for s in stats))for j in range(len(spec)-1)]
    loss=sum(max(0,.2-v)+max(0,v-.5)for v in rates)/len(rates)
    trials.append(dict(base=base,ladder=spec,rates=rates,loss=loss,receipts=receipts))
chosen=min(trials,key=lambda x:x['loss']);ladder(G/'A.ladder',chosen['ladder'])
# The same temperatures at full length form the matched B control.
ladder(G/'B.ladder',[(136,temp)for _,temp in chosen['ladder']])
receipts=batch([('hot_calB',runargs('en50_1309001','B',120000)),('hot_calC',runargs('en50_1309002','C',120000))],240)
unit=max(r['seconds']for r in receipts)/120000;block=len(chosen['ladder'])*64
work=min(8392960,max(block,int(1000/unit)//block*block))
final=dict(prior,utc=utc(),proposals_per_call=work,calibration=receipts,hot_overlap_trials=trials,selected=chosen,A=pin(G/'A.ladder'),B=pin(G/'B.ladder'),controller=pin(ROOT/'scripts/dt1336_run.py'),hot_tuning_code=pin(Path(__file__)),initial_freeze_superseded=pin(R/'INITIAL_FREEZE_SUPERSEDED.json'),selection='Mean distance of each neighbour acceptance from[.2,.5], without answer grading; extra positive-only overlap repair follows zero short-prefix swaps in initial tuning. B uses exactly the same temperatures as A at full length.')
dump('FREEZE',final);clock('final_freeze_checkpoint');print(json.dumps(dict(work=work,base=chosen['base'],rates=chosen['rates'])),flush=True)
