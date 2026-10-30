#!/usr/bin/env python3
"""Post-seal adapter for authenticated historical projections; reducers remain frozen."""
import collections,csv,json,pathlib,sys,os
import recount429_v2 as r
D=pathlib.Path(__file__).resolve().parent;old=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/structured_key_dose_frontier_20261030');which=os.environ.get('RECOUNT429_INPUT','full');out=D/('generated/v2/comparison_rebuild' if which=='rebuild' else 'generated/v2/comparison');out.mkdir(parents=True,exist_ok=True)
own=[json.loads(x) for x in (D/('generated/v2/'+which+'/measurements.jsonl')).read_text().splitlines()];producer=[json.loads(x) for x in (old/'generated/pilot_scores.jsonl').read_text().splitlines()]
def key(x):return (x['id'],x['trial'],x['language'],x['control'])
p={key(x):x for x in producer};assert len(p)==len(own)==192
coverage=collections.Counter();faults=[]
for q in own:
    v=q['measurement'];h=p[key(q)];c,d=r.projection_compare(v,h)
    for x in c:coverage[x]+=1
    for x in d:faults.append([key(q),x,v.get(x),h.get(x)])
    bo=[sum(v['opportunities'][a:b]) for a,b in r.BINS];coverage['bin_opportunities']+=1
    if bo!=h['bin_opportunities']:faults.append([key(q),'bin_opportunities',bo,h['bin_opportunities']])
cases=list(csv.DictReader((old/'PILOT_CASES.csv').open()));assert len(cases)==192
caseidx={(x['id'],int(x['trial']),x['language'],x['control'].lower()=='true'):x for x in cases};assert set(caseidx)==set(p)
for q in own:
    h=caseidx[key(q)];v=q['measurement']
    for k in ('S2','passages','extras','max_offsets','noncommuting','triangle_agreements','triangle_failures'):
        coverage['csv.'+k]+=1
        if int(h[k])!=v[k]:faults.append([key(q),'csv.'+k,v[k],h[k]])
    coverage['csv.counts']+=1
    if json.loads(h['counts'])!=v['counts']:faults.append([key(q),'csv.counts',v['counts'],h['counts']])
    coverage['csv.closures']+=1
    if v['closure_status']==h['closure_status']=='EXACT':
        if v['closures']!=int(h['closures']):faults.append([key(q),'csv.closures',v['closures'],h['closures']])
    elif v['closure_status']!='UNKNOWN' and h['closure_status']!='UNKNOWN':
        if (v['closures']>=69)!=(int(h['closures'])>=69):faults.append([key(q),'csv.closures_threshold',v['closures'],h['closures']])
    coverage['csv.E8']+=1
    if abs(float(h['E8'])-v['E8'])>1e-9:faults.append([key(q),'csv.E8',v['E8'],h['E8']])
    coverage['csv.joint']+=1
    if (h['joint'].lower()=='true')!=v['joint']:faults.append([key(q),'csv.joint',v['joint'],h['joint']])
    coverage['csv.closure_status']+=1
    if h['closure_status']!=v['closure_status']:faults.append([key(q),'csv.closure_status',v['closure_status'],h['closure_status']])
rows=json.loads((D/('generated/v2/'+which+'/rows.json')).read_text());hist=json.loads((old/'PILOT.json').read_text())['cells'];assert set(rows)==set(hist)
for arm,v in rows.items():
 h=hist[arm]
 for k,other in [('n',h['n']),('joint',h['joint']),('floor_hits',h['floor_hits']),('bins_median',h['lag_profile_medians']),('bins_pooled',h['lag_profile_pooled'])]:
    coverage['rows.'+k]+=1
    if v[k]!=other:faults.append([arm,k,v[k],other])
 for k,hk in [('E8_median','E8'),('S2_median','S2'),('triangle_median','triangle_agreements')]:
    coverage['rows.'+k]+=1
    if abs(v[k]-h[hk]['median'])>1e-9:faults.append([arm,k,v[k],h[hk]['median']])
coverage=dict(coverage);result={'records':len(own),'rows':len(rows),'coverage':coverage,'fault_count':len(faults),'faults':faults,'uncompared_producer_fields':['geometric_triangles','max_triangle_overlap','P8','median_onset','pairs_with_returns','scalar and marginal statistics'], 'note':'Closure comparison is exact for both EXACT, otherwise compares the certified threshold when both known.'}
(out/'comparison.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(json.dumps(result,indent=2)[:10000])
