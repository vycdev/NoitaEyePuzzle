"""Independent reconstruction of report fields from primitive rows."""
from scipy.stats import beta
from collections import defaultdict
import math,statistics

def rebuild(rows,allocation,arms):
    buckets=defaultdict(dict)
    for r in rows:
        t=r['trial'];a=r['id'];assert a not in buckets[t]
        h={f:r[f]>=threshold for f,threshold in [('passages',18),('extras',13),('closures',69),('noncommuting',119),('triangle_agreements',25)]}
        if r['closure_status']=='UNKNOWN':h['closures']=False
        if r['triangle_failures']:h['triangle_agreements']=False
        l=r['lag_counts'];o=r['opportunities'];s=sum(l[i] for i in range(32));bins=[range(0,4),range(4,8),range(8,16),range(16,32),range(32,64)]
        occ=[sum(l[i] for i in b)/sum(o[i] for i in b) if sum(o[i] for i in b) else None for b in bins]
        joint=all(h.values());corner=joint and s>=45 and s<=95 and occ[0] is not None and occ[1] is not None and occ[0]<=1/24 and occ[1]>=1/18
        q=r['R']>=363 and r['J']>=111 and r['M']>=252
        v=dict(r);v.update(hits=h,S2=s,joint=joint,corner=corner,Q=q,E=q and corner,occupancy=occ);buckets[t][a]=v
    result={}
    events=['joint','corner','Q','E','run13','full_run13']
    for scope in ['all','en','fi']:
      result[scope]={}
      for name in arms+[x+'_NULL' for x in arms]:
        ids=[i for i,v in allocation.items() if (scope=='all' or v['language']==scope) and (not name.endswith('_NULL') or v['null'])]
        group=[buckets[i][name] for i in ids if name in buckets[i]];n=len(ids);m=len(group)
        out={'allocated':n,'completed':m,'missing':n-m,'caps':sum(bool(v.get('cap',False)) for v in group)}
        for e in events:
            k=sum(bool(v[e]) for v in group)
            interval=[float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.] if n else [None,None]
            unknown=sum(bool(v.get('cap',False)) for v in group) if e in ('joint','corner','E') else 0
            out[e]={'count':k,'unknown':unknown,'completion_bounds':[k,k+n-m+unknown],'exact95_if_complete':interval if n==m and not unknown else None}
        out['floors']={f:sum(v['hits'][f] for v in group) for f in ['passages','extras','closures','noncommuting','triangle_agreements']}
        out['floor_bounds']={f:[k,k+n-m+(out['caps'] if f=='closures' else 0)] for f,k in out['floors'].items()}
        out['floor_exact95_if_complete']={f:([float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.] if n else [None,None]) if n==m and not (f=='closures' and out['caps']) else None for f,k in out['floors'].items()}
        out['median_S2']=statistics.median([v['S2'] for v in group]) if group else None
        out['median_J']=statistics.median([v['J'] for v in group]) if group else None
        cells=[]
        for lo,hi in [(0,4),(4,8),(8,16),(16,32),(32,64)]:cells.append([sum(v['lag_counts'][i] for v in group for i in range(lo,hi)),sum(v['opportunities'][i] for v in group for i in range(lo,hi))])
        out['occupancy_counts']=cells;out['occupancy']=[x/y if y else None for x,y in cells]
        for f in ['R','J','M','S2']:
            x=sorted(v[f] for v in group if v[f] is not None);out[f+'_quantiles']=[x[max(0,min(len(x)-1,math.ceil(p*len(x))-1))] if x else None for p in (.025,.25,.5,.75,.975)]
        pairs=[(buckets[i][name],buckets[i]['K0']) for i in ids if name in buckets[i] and 'K0' in buckets[i] and not name.endswith('_NULL')]
        out['paired_n']=len(pairs);out['paired_delta_J']=statistics.median([x['J']-y['J'] for x,y in pairs]) if pairs else None
        baseline=[buckets[i]['K0']['J'] for i in ids if 'K0' in buckets[i]]
        out['difference_of_medians_J']=out['median_J']-statistics.median(baseline) if group and baseline else None
        s=out['median_S2'];delta=out['paired_delta_J'];out['compatible']=45<=s<=95 and delta>=-10 if s is not None and delta is not None and m==n and len(pairs)==n else None
        common=[i for i in ids if name in buckets[i] and name+'_NULL' in buckets[i]] if not name.endswith('_NULL') else []
        allocated_null=sum(allocation[i]['null'] for i in ids) if not name.endswith('_NULL') else 0
        out['own_null_allocated']=allocated_null;out['own_null_missing']=allocated_null-len(common)
        out['own_null_pairs']=len(common);out['own_null_event_differences']={e:sum(bool(buckets[i][name][e]) for i in common)-sum(bool(buckets[i][name+'_NULL'][e]) for i in common) for e in events} if common else None
        out['own_null_event_difference_bounds']={e:[v-out['own_null_missing'],v+out['own_null_missing']] for e,v in out['own_null_event_differences'].items()} if common else None
        out['own_null_median_differences']={f:statistics.median([buckets[i][name][f]-buckets[i][name+'_NULL'][f] for i in common]) for f in ('S2','J','R','M')} if common and not out['own_null_missing'] else None
        if m!=n:
            out['median_S2']=None;out['median_J']=None;out['occupancy']=[None]*5
            for f in ('R','J','M','S2'):out[f+'_quantiles']=[None]*5
            out['paired_delta_J']=None;out['difference_of_medians_J']=None;out['compatible']=None
        result[scope][name]=out
    return result
