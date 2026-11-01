print('790_FACTS_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from common790 import *
p=read(D/'POWER.json');print('POWER',p['max_N_conservative'],p['conservative_seconds_per_trial'],p['nominal_N4096_forecast_seconds'])
for q,v in p['required80'].items():print('REQUIRED',q,v['n'])
for x in p['per_endpoint']:
 if x['n']==p['max_N_conservative']:print('P',x['discordance_rate'],x['share'],x['power_lower'],x['power_upper'])
for x in p['saved_rate_forecast']:print('SAVEDPOWER',x['reference'],x['endpoint'],x['saved_discordances'],x['power_at_2to1']['power_lower'])
attrs=list(rows(G/'attribution.jsonl'));out={}
for study in PRIMARY:
 vv=[r for r in attrs if r['study']==study and r['id']in PRIMARY[study]and r['CMm5']]
 sums={k:sum(r[k]for r in vv)for k in ['raw_closures','merged_closures','closure_excess','parallel_self_retrace_closures','nondegenerate_multiplicity_excess','merged_walks_without_raw_cover','X','position_edges_in_overrun']}
 totalold=sum(r['CM5F']for r in attrs if r['study']==study and r['id']in PRIMARY[study]);lost=sum(r['CM5F']and not r['resegmented_raw_joint_with_shared_fixed']for r in attrs if r['study']==study and r['id']in PRIMARY[study]);out[study]=dict(primary_corners=len(vv),sums=sums,old_passes=totalold,old_passes_lost_by_graph_preserving_resegmentation=lost,per_cell={})
 for arm in PRIMARY[study]:
  v=[r for r in vv if r['id']==arm];out[study]['per_cell'][arm]=dict(corners=len(v),raw_closure_sum=sum(x['raw_closures']for x in v),merged_closure_sum=sum(x['merged_closures']for x in v),raw_old_failures=dict(collections.Counter(','.join(x['raw_floor_failures'])or'PASS'for x in v)),raw_saved_status=dict(collections.Counter(x['raw_closure_saved_status']for x in v)),overrun_position_edge_sum=sum(x['position_edges_in_overrun']for x in v))
 print('AGGREGATE',study,out[study])
for name,v in read(D/'NULLS.json').items():
 print('NULLCOND',name,'B',v['parent']['floor_conditions']['base']['n'],v['null']['floor_conditions']['base']['n'],'old/M',v['parent']['floor_conditions']['base']['old']['k'],v['parent']['floor_conditions']['base']['merged']['k'],v['null']['floor_conditions']['base']['old']['k'],v['null']['floor_conditions']['base']['merged']['k'])
save('FACTS.json',dict(studies=out))
