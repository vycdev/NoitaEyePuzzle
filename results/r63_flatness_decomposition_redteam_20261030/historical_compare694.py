import json,pathlib,math,itertools,hashlib
D=pathlib.Path(__file__).resolve().parent
old=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane7/results/r63_flatness_decomposition_20261030/SUMMARY.json')
h=json.loads(old.read_text());n=json.loads((D/'generated/census_report/summary.json').read_text());names=h['feature_names'];mp={'all':'all_pair','own':'own_corner','both':'both_corner','Ronly':'r_only','Konly':'k_only','neither':'neither'};worst=(0,None);checks=0
for key,v in n.items():
 lang,group=key.split('/'); historical=h['summary'][lang+'/'+mp[group]]; dist=h['distributions'][lang+'/'+mp[group]]
 for arm in ('R','K'):
  x=v['arms'][arm]; y=historical[arm];assert x['n']==y['n']==dist[arm]['n']; values={'b':x['b'],'self_total':sum(x['self']),'cross_total':sum(x['pairs'])}
  values.update({f'self_{i+1}':z for i,z in enumerate(x['self'])});values.update({f'alloc_{i+1}':z for i,z in enumerate(x['alloc'])});values.update({f'cross_{i+1}_{j+1}':z for (i,j),z in zip(itertools.combinations(range(9),2),x['pairs'])});values.update({f'ordered_label_{i+1}':z for i,z in enumerate(x['ranked_labels'])});values.update({f'cumulative_top_{k}':z for k,z in zip((1,5,10,20),x['rank_shares'])})
  for name,val in values.items():
   diff=abs(val-y['mean'][names.index(name)]);checks+=1
   if diff>worst[0]:worst=(diff,(key,arm,name,val,y['mean'][names.index(name)]))
  for actual,label in zip(x['b_nearest_rank_025_50_975'],('q025','median','q975')):
   diff=abs(actual-dist[arm][label]);checks+=1
   if diff>worst[0]:worst=(diff,(key,arm,label,actual,dist[arm][label]))
assert worst[0]<1e-8,worst
newmd=(D/'generated/census_report/tables.md').read_bytes();rebmd=(D/'generated/census_rebuild/tables.md').read_bytes();assert newmd==rebmd
pilot=(D/'generated/pilot_full/tables.md').read_bytes();pilot2=(D/'generated/pilot_rebuild/tables.md').read_bytes();assert pilot==pilot2
(D/'HISTORICAL_COMPARISON.json').write_text(json.dumps({'historical_file':str(old),'historical_sha256':hashlib.sha256(old.read_bytes()).hexdigest(),'compared_values':checks,'maximum_absolute_difference':worst[0],'worst_coordinate':worst[1],'all_subsets_all_languages':'PASS','intervals':'not compared exactly: distinct 2000-draw bootstrap streams','markdown_byte_equal_pilot_and_census':True},indent=2)+'\n')
