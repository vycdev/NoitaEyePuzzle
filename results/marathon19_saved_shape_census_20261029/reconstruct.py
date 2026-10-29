#!/usr/bin/env python3
"""Independent aggregation of sealed records; no census aggregation import."""
import collections,datetime,json,math,pathlib,statistics
from scipy.stats import beta
P=pathlib.Path(__file__).resolve().parent;G=P/'generated';rows=[json.loads(x) for x in (G/'records.jsonl').open()];bins=((0,4),(4,8),(8,16),(16,32),(32,64));names=('passages','extras','max_offsets','closures','noncommuting','triangle_agreements');groups=collections.defaultdict(list);ids=set()
for r in rows:
 q=r['identity'];ident=(q['stage'],q['id'],q['trial']);assert ident not in ids;ids.add(ident);groups[(q['stage'],q['id'],q['language'])].append(r)
inv=json.loads((P/'INVENTORY.json').read_text());expected={(s,a,t) for s,v in inv['identities'].items() for a,t,c in v if not c};assert ids==expected

def summary(v):
 a=sorted(x for x in v if type(x) in (int,float) and math.isfinite(x));n=len(a)
 return {'n':n,'missing':sum(x is None for x in v),'infinite':sum(x=='inf' for x in v),'median':statistics.median(a) if n else None,'central95':[a[math.ceil(.025*n)-1],a[math.ceil(.975*n)-1]] if n else None}
def interval(k,n):return [float(beta.ppf(.025,k,n-k+1)) if k else 0,float(beta.ppf(.975,k+1,n-k)) if k<n else 1]
def event(k,n):return {'count':k,'n':n,'conditional_interval95':interval(k,n)}
result={};original={}
for key,packets in sorted(groups.items()):
 n=len(packets);out={}
 for mask in ('general','d24','dropped'):
  a=[p if mask=='general' else p[mask] for p in packets];lags=[sum(x['lag_counts'][i] for x in a) for i in range(64)];opps=[sum(x['opportunities'][i] for x in a) for i in range(64)];counts=[sum(lags[i:j]) for i,j in bins];op=[sum(opps[i:j]) for i,j in bins];hist=collections.Counter()
  for x in a:hist.update(x['run_hist'])
  out[mask]={'n':n,'lag_counts':lags,'lag_opportunities':opps,'lag_occupancy':[x/y if y else None for x,y in zip(lags,opps)],'bin_counts':counts,'bin_opportunities':op,'bin_occupancy':[x/y if y else None for x,y in zip(counts,op)],'S2_total':sum(counts[:4]),'pooled_E8':sum(counts[:2])/sum(counts[:4]) if sum(counts[:4]) else None,'packet_distributions':{k:summary([p[k] for p in a]) for k in ('S2','E8','Lmax','N4','N8','RF')},'marginals_155':[summary([p['marginals'][i] for p in a]) for i in range(4)],'histogram':dict(sorted(hist.items(),key=lambda x:int(x[0]))),'group_max_run':max(x['Lmax'] for x in a),'event':{'exact13':event(sum(x['run_exact13']>0 for x in a),n),'atleast13':event(sum(x['run_atleast13']>0 for x in a),n)}}
 out['scalars']={k:summary([p[k] for p in packets]) for k in ('b','C6')};out['floor_events']={k:event(sum(p['floor']['hits'][k] for p in packets),n) for k in names};out['joint']=event(sum(p['floor']['joint'] for p in packets),n);out['mask']=event(sum(p['mask_template'] for p in packets),n);name='/'.join(key);result[name]=out
 a=out['general'];pd={k:summary([p[k] for p in packets]) for k in ('S2','E8','b','C6','Lmax','N4','N8','RF')};pd={k:{'n':v['n'],'missing_or_infinite':v['missing']+v['infinite'],'median':v['median'],'central95':v['central95']} for k,v in pd.items()};md=[{'n':x['n'],'missing_or_infinite':x['missing']+x['infinite'],'median':x['median'],'central95':x['central95']} for x in a['marginals_155']];conv=lambda v:{'count':v['count'],'n':v['n'],'conditional_binomial_95':v['conditional_interval95']}
 original[name]={'n':n,'floor_hits':{k:out['floor_events'][k]['count'] for k in names},'events':{'six_joint':conv(out['joint']),'atleast13':conv(a['event']['atleast13']),'exact13':conv(a['event']['exact13']),'mask':conv(out['mask'])},'max_run':a['group_max_run'],'run_hist':a['histogram'],'lag_counts':a['lag_counts'],'lag_opportunities':a['lag_opportunities'],'bins':a['bin_counts'],'bin_opportunities':a['bin_opportunities'],'pooled_occupancy':a['bin_occupancy'],'pooled_E8':a['pooled_E8'],'packet_distributions':pd,'marginal_distributions':md}
assert result==json.loads((G/'detailed_tables.json').read_text());assert original==json.loads((G/'tables.json').read_text())
(G/'clean'/'independent_detailed.json').write_text(json.dumps(result,indent=2)+'\n');(G/'clean'/'independent_tables.json').write_text(json.dumps(original,indent=2)+'\n');(P/'INDEPENDENT_RECONSTRUCTION.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'packets':len(rows),'strata':len(groups),'detailed_tables_all_fields':'identical','first_tables_all_fields':'identical','method':'Separate aggregator using only sealed record fields and authenticated identity list; compare all nested values.'},indent=2)+'\n');print('PASS independent tables',len(groups),'strata',len(rows),'packets')
