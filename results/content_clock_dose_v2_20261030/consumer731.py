"""Step 731 report consumer. Inputs are per-group primitive measurement rows."""
import json, statistics, math
from collections import Counter, defaultdict
from scipy.stats import beta
BINS=((0,4),(4,8),(8,16),(16,32),(32,64))
FLOORS={'passages':18,'extras':13,'closures':69,'noncommuting':119,'triangle_agreements':25}
EVENTS=('joint','corner','Q','E','run13','full_run13')
def derive(r):
    hits={f:r[f]>=v and not(f=='closures' and r['closure_status']=='UNKNOWN') and not(f=='triangle_agreements' and r['triangle_failures']) for f,v in FLOORS.items()}
    n=r['lag_counts'];o=r['opportunities'];assert len(n)==len(o)==64 and all(0<=x<=y for x,y in zip(n,o))
    occ=[sum(n[a:b])/sum(o[a:b]) if sum(o[a:b]) else None for a,b in BINS]
    s2=sum(n[:32]);joint=all(hits.values());corner=joint and 45<=s2<=95 and occ[0] is not None and occ[1] is not None and occ[0]<=6/144 and occ[1]>=8/144
    Q=all(r[f]>=v for f,v in [('R',363),('J',111),('M',252)])
    return dict(hits=hits,joint=joint,S2=s2,occupancy=occ,corner=corner,Q=Q,E=corner and Q)
def interval(k,n):
    if n==0:return [None,None]
    return [float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.]
def quant(a,p):
    a=sorted(x for x in a if x is not None)
    return a[max(0,min(len(a)-1,math.ceil(p*len(a))-1))] if a else None
def summarize(rows, allocations, arms):
    by={};sources={}
    for r in rows:
        key=(r['trial'],r['id']);assert key not in by and r['trial'] in allocations;by[key]=r
        assert r['language']==allocations[r['trial']]['language'] and r['book_id']==allocations[r['trial']]['book']
        assert r['M']==r['R']-r['J']
        sources.setdefault(r['trial'],r['source_hash']);assert sources[r['trial']]==r['source_hash']
        assert r['id'] in arms or r['id'].endswith('_NULL') and r['id'][:-5] in arms
        d=derive(r)
        for k,v in d.items():assert r[k]==v,(key,k,r[k],v)
    result={}
    for scope in ['all','en','fi']:
      result[scope]={}
      for arm in arms+[a+'_NULL' for a in arms]:
        ids=[t for t,v in allocations.items() if (scope=='all' or v['language']==scope) and (not arm.endswith('_NULL') or v['null'])]
        rr=[by[t,arm] for t in ids if (t,arm) in by]; n=len(ids); done=len(rr);z={'allocated':n,'completed':done,'missing':n-done,'caps':sum(bool(r.get('cap',False)) for r in rr)}
        for event in EVENTS:
            k=sum(bool(r[event]) for r in rr);unknown=sum(bool(r.get('cap',False)) for r in rr) if event in ('joint','corner','E') else 0;z[event]={'count':k,'unknown':unknown,'completion_bounds':[k,k+n-done+unknown],'exact95_if_complete':interval(k,n) if n==done and not unknown else None}
        z['floors']={f:sum(r['hits'][f] for r in rr) for f in FLOORS}
        z['floor_bounds']={f:[k,k+n-done+(z['caps'] if f=='closures' else 0)] for f,k in z['floors'].items()}
        z['floor_exact95_if_complete']={f:interval(k,n) if n==done and not (f=='closures' and z['caps']) else None for f,k in z['floors'].items()}
        z['median_S2']=statistics.median([r['S2'] for r in rr]) if rr else None
        z['median_J']=statistics.median([r['J'] for r in rr]) if rr else None
        z['occupancy']=[sum(sum(r['lag_counts'][a:b]) for r in rr)/sum(sum(r['opportunities'][a:b]) for r in rr) if sum(sum(r['opportunities'][a:b]) for r in rr) else None for a,b in BINS]
        z['occupancy_counts']=[[sum(sum(r['lag_counts'][a:b]) for r in rr),sum(sum(r['opportunities'][a:b]) for r in rr)] for a,b in BINS]
        for field in ['R','J','M','S2']:
            z[field+'_quantiles']=[quant([r[field] for r in rr],p) for p in (.025,.25,.5,.75,.975)]
        paired=[(by[t,arm],by[t,'K0']) for t in ids if (t,arm) in by and (t,'K0') in by and not arm.endswith('_NULL')]
        z['paired_n']=len(paired);z['paired_delta_J']=statistics.median([a['J']-b['J'] for a,b in paired]) if paired else None
        k0=[by[t,'K0']['J'] for t in ids if (t,'K0') in by];z['difference_of_medians_J']=z['median_J']-statistics.median(k0) if rr and k0 else None
        z['compatible']=45<=z['median_S2']<=95 and z['paired_delta_J']>=-10 if z['median_S2'] is not None and z['paired_delta_J'] is not None and done==n and len(paired)==n else None
        nt=[t for t in ids if (t,arm) in by and (t,arm+'_NULL') in by] if not arm.endswith('_NULL') else []
        allocated_null=sum(allocations[t]['null'] for t in ids) if not arm.endswith('_NULL') else 0
        z['own_null_allocated']=allocated_null;z['own_null_missing']=allocated_null-len(nt)
        z['own_null_pairs']=len(nt);z['own_null_event_differences']={e:sum(bool(by[t,arm][e]) for t in nt)-sum(bool(by[t,arm+'_NULL'][e]) for t in nt) for e in EVENTS} if nt else None
        z['own_null_event_difference_bounds']={e:[v-z['own_null_missing'],v+z['own_null_missing']] for e,v in z['own_null_event_differences'].items()} if nt else None
        z['own_null_median_differences']={f:statistics.median([by[t,arm][f]-by[t,arm+'_NULL'][f] for t in nt]) for f in ('S2','J','R','M')} if nt and not z['own_null_missing'] else None
        if done!=n:
            z['median_S2']=None;z['median_J']=None;z['occupancy']=[None]*5
            for f in ('R','J','M','S2'):z[f+'_quantiles']=[None]*5
            z['paired_delta_J']=None;z['difference_of_medians_J']=None;z['compatible']=None
        result[scope][arm]=z
    return result
def render(z):
    s=['|Scope|Arm|Complete / allocated|Median S2|Median J|Paired ΔJ|Difference of medians|Compatible|Joint|Corner|Q|E|Run13|Full run13|','|---|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|']
    for scope,arms in z.items():
      for a,v in arms.items():
        vals=[scope,a,f"{v['completed']}/{v['allocated']}",v['median_S2'],v['median_J'],v['paired_delta_J'],v['difference_of_medians_J'],v['compatible']]+[v[e]['count'] for e in EVENTS]
        s.append('|'+ '|'.join(map(str,vals))+'|')
    return '\n'.join(s)+'\n'
def dump(z):return json.dumps(z,sort_keys=True,allow_nan=False,indent=2)+'\n'
