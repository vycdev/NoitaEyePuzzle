"""Post-pilot descriptions only. Does not change kernels, gates or predictions."""
from runtime895 import *
checkpoint('report_diagnostic_before')
tab=read(D/'KERNELS.json')['machines']['I_ARC'];groups=collections.defaultdict(list)
for line in (G/'pilot_packets.jsonl').open():
 p=json.loads(line);groups[p['plan']].append(p)
out={}
for plan,packets in groups.items():
 counts=np.zeros((5,6,2),np.int64);expected=np.zeros((5,6));exact=[[]for _ in range(5)];deep=[];bm=[];variances=[];clauses=[];obsclauses=[]
 for p in packets:
  pt=p['pt'];rates=np.array(tab[str(p['forecast']['A'])]['rates'],dtype=float);rates=np.nan_to_num(rates);deep.append(np.array(p['forecast']['census'])[:,4:].sum(axis=1).tolist());bm.append(p['forecast']['bins_mean'])
  vs=[pmf(p['forecast']['census'][b],rates[b])for b in range(5)];variances.append([float(np.dot(np.arange(len(v))**2,v)-np.dot(np.arange(len(v)),v)**2)for v in vs])
  clauses.append([mass(vs[0],0,6),mass(vs[1],8),mass(vs[2],0,24),mass(vs[3],28),mass(vs[4],0,24)])
  b=p['row']['bins'];obsclauses.append([b[0]<=6,b[1]>=8,b[2]<=24,b[3]>=28,b[4]<=24])
  for a,b,f in TREE:
   depth=0
   for lag in range(1,65):
    t=f+lag;depth=depth+1 if pt[a][t]==pt[b][t]else 0;bi=next(j for j,(lo,hi)in enumerate(BINS)if lo<=lag<=hi);d=min(depth,5)
    counts[bi,d,0]+=int(p['S'][a][t]==p['S'][b][t]);counts[bi,d,1]+=1;expected[bi,d]+=rates[bi,d]
    if depth>=5:exact[bi].append(depth)
 observed=np.array([p['row']['bins']for p in packets]);predmean=np.array(bm);predvar=np.array(variances)
 errors=[]
 for b in range(5):
  for d in range(6):
   k,n=map(int,counts[b,d])
   if n:errors.append(dict(bin=b+1,depth=d,ties=k,slots=n,rate=k/n,kernel_expected_rate=float(expected[b,d]/n),extra_ties_per_packet=float((k-expected[b,d])/len(packets))))
 out[plan]=dict(n=len(packets),mean_bins=observed.mean(axis=0).tolist(),forecast_mean_bins=predmean.mean(axis=0).tolist(),residual_mean_bins=(observed-predmean).mean(axis=0).tolist(),actual_bin_variance=observed.var(axis=0).tolist(),forecast_bin_variance=(predvar.mean(axis=0)+predmean.var(axis=0)).tolist(),clause_forecast=np.mean(clauses,axis=0).tolist(),clause_measured=np.mean(obsclauses,axis=0).tolist(),deep_slots_mean=np.mean(deep,axis=0).tolist(),deep_slots80=np.quantile(deep,[.1,.9],axis=0).T.tolist(),depth5plus_exact_mean=[statistics.mean(x)if x else None for x in exact],worst_slot_residuals=sorted(errors,key=lambda r:-abs(r['extra_ties_per_packet']))[:8],observed_CMm5=sum(p['row']['CMm5']for p in packets))
write(D/'PILOT_DIAGNOSTIC.json',dict(report_only=True,post_hoc=True,no_tuning=True,plans=out,clause_order=['bin1<=6','bin2>=8','bin3<=24','bin4>=28','bin5<=24']))
# Retain the original before-encryption forecast seal, adding only descriptions.
f=read(D/'FORECAST.json');f['summary_report_only']={plan:dict(mean_bins=z['forecast_mean_bins'],depth_slots_mean=z['deep_slots_mean'])for plan,z in out.items()};write(D/'FORECAST.json',f)
r=read(D/'REQUIREMENT.json');r['report_only_existing_text_census']={plan:dict(mean=z['deep_slots_mean'],central80=z['deep_slots80'])for plan,z in out.items()};write(D/'REQUIREMENT.json',r)
checkpoint('report_diagnostic_complete',plans=len(out))
