import json,pathlib,collections,re,hashlib,datetime
p=pathlib.Path(__file__).resolve().parent; old=p.parent/'k0_canonical_factory_eight_baseline_completion_20261030';x=json.loads((p/'generated/first/result.json').read_text());pilot=json.loads((p/'generated/pilot_sealed.json').read_text());d=x['differences'];q=[z for z in d if z['layer']=='companion'];s=[z for z in d if z['layer']=='score'];
def key(z):return (z['trial'],z['path'],z['left'],z['right'])
qc=collections.Counter(key(z) for z in q);sc=collections.Counter(key(z) for z in s);assert qc==sc
# Earlier flat list omits trial identifiers; compare its full multiset and preserve the trial-aware independent table.
def historical_key(z):
 path=re.sub(r'\[(\d+)\]',r'/\1',z['path'].replace('.','/'))
 if z['layer']=='companion Q':path='$/Q'+path[1:];layer='companion'
 elif z['layer']=='SHARED score':layer='score'
 else:raise ValueError(z)
 return (layer,path,z['a'],z['b'])
def own_key(z):return (z['layer'],z['path'],z['left'],z['right'])
reports={}
for f,sel in [('PILOT_COMPARISON.json',set([398100000,398100006])),('REMAINING_COMPARISON.json',set([398100007,398100001,398100008,398100002,398100015,398100003])),('REBUILD_COMPARISON.json',set(r['trial'] for r in x['rows']))]:
 h=json.loads((old/f).read_text()); ours=[v for v in d if v['trial'] in sel]; same=collections.Counter(map(historical_key,h['representation_differences']))==collections.Counter(map(own_key,ours));reports[f]={'path_spelling_multiset_equal':same,'prior_status':h['status'],'prior_physical':h['physical_matched'],'prior_full':h['full_matched'],'semantic':h['semantic_difference']};assert same
hs=json.loads((old/'SUMMARY_COMPARISON.json').read_text()); c=json.loads((old/'CLOSEOUT.json').read_text());su=x['summary'];assert hs['summary']['E8']['median']==su['E8_median'] and hs['summary']['S2']['median']==su['S2_median'] and hs['summary']['joint']==su['joint']
result={'prior_comparisons':reports,'prior_summary_status':hs['status'],'prior_closeout_status':c['status'],'summary':su,'independent_unique_trial_Q_paths':len(qc),'repeated_score_Q_paths':len(sc),'counter_equal_with_trial':qc==sc,'distinct_Q_paths_ignoring_trial':len({z['path'] for z in q}),'spellings':dict(collections.Counter(z['left']+' vs '+z['right'] for z in d)),'per_trial':{str(r['trial']):{'physical_match':r['physical_match'],'full_match':r['full_match'],'fields':r['fields']} for r in x['rows']},'earlier_path_table_has_trial_labels':False,'note':'Earlier aggregate representation list omits trial, so trial-aware prior multiset equality cannot be asserted; independently observed paired Q projections do carry trial.'}
(p/'RESULTS.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(json.dumps(result,indent=2)[:5000])
