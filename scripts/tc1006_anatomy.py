"""Post-seal synthetic-only bound anatomy; never changes search or grading."""
import sys;sys.dont_write_bytecode=True
from tc1006_recount import parse_input,pcost
from tc1006_models import pull
from tc1006_common import *
def conflicts(d,w,orth):
 A=d['A'];rs=[3*a for a in range(A)]if A<=27 else[83*a//A for a in range(A)];P=[pull('M61_A4',tuple(w),a,A)for a in range(A)];groups=[[a for a in range(A)if not pcost(x,a,A,orth)]for x in range(A)];out=[]
 for b,crib in enumerate(d['crib']):
  n=0
  for t in range(1,len(crib)):
   S={rs[a]for a in groups[crib[t]]}
   for s in range(t-1,-1,-1):
    if not any((rs[a]==P[a][p])==(d['ct'][b][s]==d['ct'][b][t])for a in groups[crib[s]]for p in S):n+=1
    S={P[a][p]for a in groups[crib[s]]for p in S}
  out.append(n)
 return out

def main():
 clock('stage7_anatomy_before');calls=[json.loads(x)for x in(G/'calls1006.jsonl').read_text().splitlines()];r=[];timings=collections.defaultdict(list);rates=collections.defaultdict(lambda:collections.Counter())
 for s in calls:
  if not(s['name'].startswith('PILOT_')or s['name'].startswith('LAD_')):continue
  ks=[json.loads(x)for x in(G/'outputs'/(s['name']+'.jsonl')).read_text().splitlines()if '"keyword_stats"'in x];stage='pilot_e'+str(s['e'])if s['name'].startswith('PILOT')else f'ladder_A{s["A"]}_L{sum(map(len,parse_input(G/"inputs"/(s["name"]+".in"))["crib"]))}_e{s["e"]}'
  rates[stage].update(dict(words=s['words'],root_pruned=s['root_pruned'],bound_checks=s['bound_checks'],bound_pruned=s['bound_pruned']))
  timings[stage] += [k['seconds']for k in ks if k['root_pruned']]
  if s['status']=='UNKNOWN':
   d=parse_input(G/'inputs'/(s['name']+'.in'));last=ks[-1];free=conflicts(d,last['w'],True);nominal=conflicts(d,last['w'],False);assert sum(free)==last['intervals']
   r.append(dict(call=s['name'],A=s['A'],e=s['e'],keyword=last['w'],root_lb=last['root_lb'],free_class_interval_conflicts=free,nominal_spelling_interval_conflicts=nominal,masks_in_last_keyword=last['masks'],oracles_in_last_keyword=last['oracles'],latent_naming_nodes_in_last_keyword=last['nodes'],last_keyword_seconds=last['seconds'],why='Independent interval reachability admits potentially different free-class choices per interval; it does not enforce a single consistent choice jointly across all intervals and bodies. A root bound<=e permits the keyword. Crib/free-letter enumeration or latent naming then remains expensive.'))
 prices={}
 for k,ts in timings.items():
  ts.sort();prices[k]=dict(root_refutations=len(ts),median_seconds=ts[len(ts)//2]if ts else None,p95_seconds=ts[math.ceil(.95*len(ts))-1]if ts else None,max_seconds=max(ts,default=0),**rates[k],root_pruning_rate=rates[k]['root_pruned']/rates[k]['words'])
 write(R/'ANATOMY1006.json',dict(capped_keyword_anatomy=r,per_keyword_refutation=prices,posthoc_diagnostic_only=True,solver_and_grades_unchanged=True));clock('stage7_anatomy_checkpoint',capped_calls=len(r))
if __name__=='__main__':main()
