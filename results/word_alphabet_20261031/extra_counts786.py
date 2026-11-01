print('786_EXTRA_COUNTS_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base786 import *
import reduce786 as V

def eye_bins():
 prefix=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20];fork={(i,j):prefix[k] for k,(i,j) in enumerate(itertools.combinations(range(9),2))};nodes={}
 for i in range(9):
  for t in range(L[i]):nodes[i,t]=(t,min(j for j in range(9) if j==i or fork[tuple(sorted((i,j)))]>t))
 sites=[tuple(s) for s in read(ROOT/'results/eye_return_ties_20261030/SITES.json')['all_sites']];event=[];rank=[];raw=[]
 for lo,hi in [(1,4),(5,8),(9,16),(17,32),(33,64)]:
  current=[(i,j,t) for i,j,t in sites if lo<=t-fork[i,j]<=hi];raw.append(len(current));event.append(len({tuple(sorted((nodes[i,t],nodes[j,t]))) for i,j,t in current}));total=0
  for t in sorted({t for i,j,t in current}):
   groups=[{i} for i in range(9)];used=set()
   for i,j,tt in current:
    if tt!=t:continue
    used.update([i,j]);a=next(g for g in groups if i in g);b=next(g for g in groups if j in g)
    if a is not b:a.update(b);groups.remove(b)
   total+=len(used)-sum(bool(g&used) for g in groups)
  rank.append(total)
 assert raw==[4,11,17,34,17];return dict(raw=raw,event=event,rank=rank)

def run():
 clock('extra_counts_before');targets=eye_bins();rs=list(rows(G/'main/rows.jsonl'));out={}
 for a in BUILT+REFS+[a+'_NULL' for a in BUILT]:
  out[a]={}
  for lang in ['all','en','fi']:
   v=[r for r in rs if r['id']==a and(lang=='all' or r['language']==lang)];c=[r for r in v if r['CMm5']];out[a][lang]={}
   for group,vv in [('all',v),('corners',c)]:
    out[a][lang][group]=dict(n=len(vv),bins_midrank={field:[V.rank([dict(x=r[field][i]) for r in vv],'x',targets[k][i]) for i in range(5)] for field,k in [('bins','raw'),('event_bins','event'),('rank_bins','rank')]},gap_midrank={str(g):V.rank([dict(x=r['raw'][g-2]) for r in vv],'x',t) for g,t in zip(range(2,13),[5,9,26,11,12,12,11,18,11,10,7])},within_body_mean_lags1_64=[sum(r['doubles'] for r in vv)/len(vv)]+[sum(r['raw'][g-2] for r in vv)/len(vv) for g in range(2,65)] if vv else None)
 mean_bounds={}
 for a in sorted({r['id'] for r in rs}):
  for lang in ['all','en','fi']:
   vv=[r for r in rs if r['id']==a and(lang=='all' or r['language']==lang)];n=len(vv)
   def bound(values,upper):
    mean=sum(values)/n;radius=upper*math.sqrt(math.log(40)/(2*n));return dict(mean=mean,finite_sample95_conservative=[max(0.,mean-radius),min(upper,mean+radius)],bound=[0,upper])
   mean_bounds[a+'/'+lang]=dict(tied_by_lag1_64=[bound([r['lag'][g-1] for r in vv],36) for g in range(1,65)],within_body_by_gap1_64=[bound([r['doubles'] if g==1 else r['raw'][g-2] for r in vv],1027-9*g) for g in range(1,65)])
 save('MEAN_COUNT_INTERVALS.json',dict(weight=0,cells=mean_bounds,method='Exact sample means with nonsimultaneous finite-sample95% conservative Hoeffding bounds over independent bounded trial-level counts. Positions within a block are not treated as independent. These are guaranteed concentration intervals, not nominal-exact binomial intervals for a nonbinary mean.'))
 report_pairs={}
 for source in ['WP','WF']:
  for lang in ['all','en','fi']:
   vv=[r for r in rs if lang=='all' or r['language']==lang];a=[r for r in vv if r['id']=='I41_'+source];b=[r for r in vv if r['id']=='K41_'+source];report_pairs[source+'/'+lang]={e:V.pair(a,b,e) for e in EVENTS}
 save('REPORT_ONLY_PAIRED_LANGUAGE.json',dict(weight=0,I41_against_K41=report_pairs,H82_against_K41='NOT_BUILT: no zero-valued comparison'))
 save('EYE_COUNTER_PLACEMENTS.json',dict(status='DONE',weight=0,Eye_targets=targets,target_source='Only SITES committed ties and the fixed prefix tree; event node identities follow prefix partitions. No raw labels reconstructed.',cells=out));checkpoint('extra_counts',status='DONE')
if __name__=='__main__':run()
