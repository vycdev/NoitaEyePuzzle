"""Same serialized-data finalizer for pilot rehearsal and sealed main."""
from common import *
from collections import defaultdict,Counter
from scipy.stats import fisher_exact
from eye import burst_lengths
READERS=['LF4','LF3','K0'];CELLS=['k0','k1','k2','k3','k4','fixed2','free_text']
def aggregate(path):
 groups=defaultdict(list);nrows=0;lawticks=0;replay=0
 with Path(path).open() as f:
  for line in f:
   q=json.loads(line);m=[v=='=' for v in q['mask']];bs=burst_lengths(m,24);assert bs==q['bursts'];assert q['exact_mask']==(q['mask']=='='*24+'!'*4+'='*4+'!'*4+'='*13);fork=q['mask'].find('!',24);q['return13']=('='*13 in q['mask'][fork+1:]) if fork>=0 else False;groups[q['reader'],q['cell']].append(q);nrows+=1;lawticks+=49;replay+=98 if 'key' in q else 0
 out={};pool={r:Counter() for r in READERS}
 for r in READERS:
  out[r]={}
  for c in CELLS:
   qs=groups[r,c];n=len(qs);hist=Counter(v for q in qs for v in q['bursts']);cal=defaultdict(lambda:[0,0]);supports=defaultdict(list)
   for q in qs:
    z=q['calibration'];v=cal[z['m'],z['A']];v[0]+=int(z['success']);v[1]+=1
    for tick,s in q['supports']:supports[tick].append(s)
   if c in ('k1','k2','k3','k4'):pool[r].update(hist)
   out[r][c]={'pairs':n,'exact_mask':ci(sum(q['exact_mask'] for q in qs),n),'any13':ci(sum(q['any13'] for q in qs),n),'return13':ci(sum(q['return13'] for q in qs),n),'bursts':dict(sorted(hist.items())),'total_bursts':sum(hist.values()),'length4_pairs':ci(sum(4 in q['bursts'] for q in qs),n),'max_burst':max(hist,default=0),'guards':sum(q['guards'] for q in qs),'support_mean':{str(t):sum(a)/len(a) for t,a in supports.items()},'uniform_probe_calibration':[{'m':m,'A':A,'prediction':m/A,**ci(x,n)} for (m,A),(x,n) in sorted(cal.items())]}
   if c=='k0':assert not out[r][c]['exact_mask']['hits'] and out[r][c]['any13']['hits']==n and not hist
 power={}
 for other in ('LF3','K0'):
  a,b=pool['LF4'],pool[other];table=[[a[4],sum(a.values())-a[4]],[b[4],sum(b.values())-b[4]]]
  power[other]={'table':table,'two_sided_fisher_p':float(fisher_exact(table,alternative='two-sided').pvalue)}
 # The binding LF4-v-LF3 power rule also reports the stipulated K0 comparison.
 passed=all(x['two_sided_fisher_p']<.01 for x in power.values())
 # Pool counts use one common sample count per k, not equal burst probabilities.
 smooth={}
 for r,h in pool.items():
  bins=[h[j] for j in range(1,25)]+[sum(v for j,v in h.items() if j>=25)]
  smooth[r]={'counts':bins,'alpha':.5,'probabilities':[(v+.5)/(sum(bins)+12.5) for v in bins]}
 return {'rows':nrows,'exact_predicate_ticks':lawticks,'independent_replay_characters':replay,'cells':out,'pooled_bursts':{r:dict(sorted(h.items())) for r,h in pool.items()},'power':power,'power_pass':passed,'eye_spectrum':smooth,'scope':'95% Clopper-Pearson intervals use independent replicate pairs within each fixed cell; cells/readers are matched. Burst-level Fisher is the requested pilot statistic; bursts in a pair are dependent. Eye spectra are pooled k1–k4 burst frequencies with Jeffreys .5 smoothing in bins1..24,>=25, and yield descriptive composite likelihood ratios only.'}
def main():
 mode=sys.argv[1];clock(mode+' before finalizer');z=aggregate(GEN/(mode+'.jsonl'));save(mode.upper()+'.json',z);clock(mode+' finalizer checkpoint');print(json.dumps({'mode':mode,'power':z['power'],'pass':z['power_pass'],'rows':z['rows']}))
if __name__=='__main__':main()
