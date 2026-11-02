"""Posthoc description of saved control; changes no model, rule or label."""
from runtime897 import *
from features897 import census,outcomes
from kernel897 import ids
from scipy.special import expit

def run():
 checkpoint('report_control_diagnostic_before')
 kt=read(D/'KERNELS2.json');tot=np.zeros((5,6,3));n=0
 for line in (G/'control_packets.jsonl').open():
  p=json.loads(line);x=census(p['pt'],TREE);y=outcomes(p['S'],TREE);model=kt['machines']['I_ARC'][str(p['forecast']['A'])]
  z=np.array(model['beta'])[ids(x)].sum(axis=1);bucket=x[:,12]*2+(x[:,1]>=4)
  rate=expit(z[None,:]+np.array(model['offsets'])[:,bucket]).mean(axis=0)
  for b in range(5):
   for d in range(6):
    flag=(x[:,12]==b)&(np.minimum(x[:,1],5)==d);tot[b,d]+=[y[flag].sum(),rate[flag].sum(),flag.sum()]
  n+=1
 rows=[]
 for b in (0,4):
  for d in range(6):
   obs,pred,nn=tot[b,d];rows.append(dict(bin=b+1,depth=d,slots=int(nn),observed_ties=int(obs),expected_ties=float(pred),forecast_excess_per_packet=float((pred-obs)/n)))
 write(D/'CONTROL_DIAGNOSTIC.json',dict(report_only=True,posthoc=True,no_estimator_changes=True,n=n,rows=rows))
 groups=collections.defaultdict(list);pairs=list(itertools.combinations(range(9),2))
 for line in(ROOT/'results/yield_kernel_20261102/generated/pilot_packets.jsonl').open():
  packet=json.loads(line);paircounts=[]
  for a,b,f in TREE:paircounts.append(sum(packet['S'][a][f+t]==packet['S'][b][f+t]for t in range(1,5)))
  groups[packet['plan']].append(paircounts)
 extra={}
 for plan,data in groups.items():
  z=np.array(data,float);cov=np.cov(z,rowvar=False,ddof=0);shared=disjoint=0.
  for i in range(36):
   for j in range(i):
    if set(pairs[i])&set(pairs[j]):shared+=2*cov[i,j]
    else:disjoint+=2*cov[i,j]
  extra[plan]=dict(sum_pair_variances=float(np.trace(cov)),shared_body_covariance_contribution=float(shared),
                   disjoint_pair_covariance_contribution=float(disjoint),total_variance=float(z.sum(axis=1).var()))
 diagnosis=read(D/'DIAGNOSIS.json');diagnosis['additional_report_only_early_covariance']=extra;write(D/'DIAGNOSIS.json',diagnosis)
 checkpoint('report_control_diagnostic_complete',n=n)
if __name__=='__main__':run()
