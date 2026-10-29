"""Post-close historical field comparison, preserving absent and digest-only fields."""
import hashlib,json
from pathlib import Path
from validators import verify_rooted
P=Path(__file__).resolve().parent
OLD=Path('/Users/vycdev/code/NoitaEyePuzzle-lane14/results/training_functional_sixteen_20261029')
HIST=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/training_vs_functional_key_freedom_20261029')
def digest(obj):return hashlib.sha256(json.dumps(obj,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def main():
 new=json.loads((P/'generated/CENSUS.json').read_text()); prior=json.loads((OLD/'generated/CENSUS_SEALED.json').read_text())['cases']; old={x['id']:x for x in prior}
 # Only the exact named, pinned compact records are opened after closure.
 historical={name:json.loads((HIST/name).read_text()) for name in ('CLASS_COUNTS.json','CENSUS.json','INJECTION_CERTIFICATES.json')}
 summary=json.loads((OLD/'SUMMARY.json').read_text()); pilots=json.loads((OLD/'PILOT_CERTIFICATES.json').read_text())
 inputs=json.loads((P/'generated/packets.json').read_text())['rows']; inp={x['packet']['id']:x for x in inputs}
 old179={x['id']:x for x in historical['CLASS_COUNTS.json']['cases']}
 inj179={x['id']:x for x in historical['INJECTION_CERTIFICATES.json']['cases']}
 def nested(obj):
  if isinstance(obj,dict):
   yield obj
   for v in obj.values():yield from nested(v)
  elif isinstance(obj,list):
   for v in obj:yield from nested(v)
 pc={x['id']:x for x in nested(pilots) if isinstance(x.get('id'),str) and x['id'].startswith('pilot_') and 'closure' in x}
 out=[]
 for row in new:
  x=old[row['id']];mismatch=[];explicit=0;digests=0
  def same(name,a,b):
   nonlocal explicit
   explicit+=1
   if a!=b:mismatch.append(name)
  for f in ('count','initial_query_sites','initial_deck_count','query_visits','common_letters','menu','bodies'):same(f,row[f],x[f])
  same('closure_sites',[z['site'] for z in row['closure']],[z['site'] for z in x['closure']])
  same('letters_length',len(row['letters']),len(x['letters']))
  for a,(v,w) in enumerate(zip(row['letters'],x['letters'])):
   for name,value in [('action_query_sites',v['action_query_sites']),('layer_query_sizes',list(map(len,v['layer_query_sites']))),('free_layers',v['free_layers']),('selected_layer',v['selected_layer']),('selected_layer_unqueried_sites',v['selected_layer_unqueried_sites']),('distinct_actions',len(v['actions']))]:same(f'{a}:{name}',value,w[name])
   # Old digest is of sorted layer sets and lexicographic {pair,action} rows.
   j=v['selected_layer']; entries=[{'pair':None if j is None else e['transcript'][j],'action':e['action']} for e in v['actions']]
   for name,value in [('layer_query_sha256',digest(v['layer_query_sites'])),('action_list_sha256',digest(entries))]:
    digests+=1
    if value!=w[name]:mismatch.append(f'{a}:{name}')
  if row['id'] in old179:
   y=old179[row['id']];c=y['counts']
   for f,v in [('initial_query_sites',row['initial_query_sites']),('initial_deck_count',row['initial_deck_count']),('query_visits',row['query_visits']),('exact_restricted_class_count',row['count'])]:same('179:'+f,str(v) if f in ('initial_deck_count','exact_restricted_class_count') else v,str(c[f]) if f in ('initial_deck_count','exact_restricted_class_count') else c[f])
   same('179:menu',row['menu'],y['menu'])
   z=inj179[row['id']];same('179:common_letters',row['common_letters'],z['common_letters'])
   pp=z['closure'];parents={a['site']:None if a['parent'] is None else (a['parent'],a['letter']) for a in pp};k=inp[row['id']]['key'];actions=list(map(tuple,k['U']));choices=[[tuple(e['action']) for e in a['actions']] for a in row['letters']]
   same('179:certificate_valid',verify_rooted(83,k['r'],actions,choices,parents),True)
  if row['id'].startswith('pilot_'):
   cert=pc.get(row['id'])
   if cert is None:mismatch.append('pilot_certificate_unavailable')
   else:
    pp=cert['closure'];parents={a['site']:None if a['parent'] is None else (a['parent'],a['letter']) for a in pp};k=inp[row['id']]['key'];actions=list(map(tuple,k['U']));choices=[[tuple(e['action']) for e in a['actions']] for a in row['letters']]
    same('pilot:certificate_valid',verify_rooted(83,k['r'],actions,choices,parents),True)
  out.append({'id':row['id'],'explicit_fields':explicit,'digest_fields':digests,'mismatches':mismatch})
 report={'cases':out,'summary_loaded':bool(summary),'pilot_certificate_file_loaded':bool(pilots),'historical_179_loaded':{k:bool(v) for k,v in historical.items()},'limitations':['207 action arrays and layer sets are digest-only in its census','179 response tables were not replayed','equal_on_reachable_actions semantics UNVERIFIED; no claim'],'mismatch_count':sum(len(x['mismatches']) for x in out)}
 (P/'generated/COMPARISON.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
if __name__=='__main__':main()
