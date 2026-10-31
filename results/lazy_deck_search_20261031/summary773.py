print('773_SUMMARY_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys;from pathlib import Path;sys.path.insert(0,str(Path(__file__).resolve().parent))
from common773 import *
from reducers773 import summarize,rstar,quantile
import statistics
clock('summary_before')
land=read('LANDSCAPE_ROWS.json');assert len(land)==14*4*9
summary=[]
a4tags=[749200000,749200001]+list(range(753500000,753500006))
for dose in [1,2,3,4,6,8,12,16,24]:
 rows=[r for r in land if r['tag'] in a4tags and r['kind']=='mixed' and r['dose']==dose]
 summary.append(dict(dose=dose,packets=8,D_median_of_medians=statistics.median(r['D']['median'] for r in rows),DL_median_of_medians=statistics.median(r['DL']['median'] for r in rows),DL_median_above_random_q99=sum(r['DL']['median']>r['random_q99'] for r in rows),capped=sum(r['capped'] for r in rows),evals_per_cpu_second_median=statistics.median(r['evaluations_per_cpu_second'] for r in rows)))
save('LANDSCAPE_SUMMARY.json',dict(rows=summary,rstar=rstar([r for r in land if r['tag'] in a4tags]),row_count=len(land),keys=sum(r['n'] for r in land),legality='Every scored mutation accepted only after exact m-pair/action/no-double and reader distinctness checks.',dose_warning='Sequential accepted unit replacements can revisit or cancel earlier units. Mixed proposals use70/20/10; unavailable readers are rejected and redrawn. Per-type strata are separate. Caps are retained lower bounds; a capped median comparison cannot establish exact slope reach.'))
g=read('INSTRUMENT_GATE.json');out={}
for name in ['anneal','random']:
 out[name]={}
 for n in [6,7]:
  rr=[r for r in g[name] if r['n']==n];hits=[r for r in rr if r['status']=='FOUND'];out[name][str(n)]=dict(found=len(hits),started=len(rr),median_cpu=statistics.median(r['first_cpu'] for r in hits),median_evaluations=statistics.median(r['evaluations'] for r in hits))
save('INSTRUMENT_SUMMARY.json',dict(pass_all=g['pass_all'],cells=out,reason='Both methods find12/12 first classes; annealer median evaluations exceed sampler, so the required advantage fails.',reference_N7_CNF_median_CPU=19.08))
full=read('FULL_SIZE_ROWS.json');assert len(full)==9*9
ff=[]
for dose in [0,1,2,4,8,16,32,64,'random']:
 rr=[r for r in full if r['cell']=='K0_W1' and r['dose']==dose]
 ff.append(dict(dose=dose,nblocks=len(rr),DL_median_of_medians=statistics.median(r['DL']['median'] for r in rr),DL_range=[min(r['DL']['median'] for r in rr),max(r['DL']['median'] for r in rr)],evals_per_cpu_second_median=statistics.median(r['evals_per_cpu_second'] for r in rr),all_lower_bound=True,pruned_evaluations=sum(r['capped'] for r in rr)))
save('FULL_SIZE_SUMMARY.json',dict(K0=ff,N13=[r for r in full if r['cell']=='N13'],balanced_blocks=dict(EN=4,FI=4),actual_core_pairs=8,beam256=True))
clock('summary_checkpoint')
