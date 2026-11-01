print('790_VALIDATION_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from census790 import *
def independent_counts(rr):
 # Separate straight Boolean arithmetic, no predicates/evaluate/summarize call.
 vals=[]
 for r in rr:
  B=(not r['doubles'])and 45<=r['S2']<=95 and r['bins'][0]<=6 and r['bins'][1]>=8 and 327<=r['R']<=399 and 100<=r['J']<=122
  shared=r['noncommuting']>=119 and r['triangle_agreements']>=25 and r['triangle_failures']==0
  old=shared and r['passages']>=18 and r['extras']>=13 and r['closures']>=69 and r['closure_status']!='UNKNOWN'
  new=shared and r['merged_windows']>=12 and r['closures_m']>=7
  le=max(r['component_sizes'],default=1)<=5;f=r['component_sizes'].count(5)>=12
  vals.append((B,old,new,le,f,B and old and le and f,B and new and le))
 ct=[0]*4
 for v in vals:ct[(2 if v[5]else 0)+(1 if v[6]else 0)]+=1
 return vals,ct

def main():
 clock('validation_before');by=load();old=read(G/'census/CENSUS_ALL.json');fresh=build(by);assert canon(old)==canon(fresh),'full canonical rebuild'
 empty=G/'empty_rebuild';assert not empty.exists();export(fresh,empty)
 for n in ['CENSUS_ALL.json','CENSUS.md','CENSUS_782.json','CENSUS_787.json','NULLS.json']:assert (empty/n).read_bytes()==(G/'census'/n).read_bytes(),n
 checked=0;discordant=0
 for name,g in old['groups'].items():
  study,a,tag=name.split('/',2);v=[r for r in by[study]if r['id']==a and(tag=='all'or tag in ['en','fi']and r['language']==tag or tag.startswith('book/')and str(r['book'])==tag[5:])]
  vals,ct=independent_counts(v);assert len(v)==g['n']and ct==g['final_old_new']['table00_01_10_11'];assert sum(x[5]for x in vals)==g['events']['CM5F']['k']and sum(x[6]for x in vals)==g['events']['CMm5']['k']
  for mask,pos in [('ALL',None),('base',0),('base5',3),('base5F',4)]:
   selected=[x for x in vals if mask=='ALL'or mask=='base'and x[0]or mask=='base5'and x[0]and x[3]or mask=='base5F'and x[0]and x[3]and x[4]]
   assert len(selected)==g['floor_conditions'][mask]['n'];assert sum(x[1]for x in selected)==g['floor_conditions'][mask]['old']['k'];assert sum(x[2]for x in selected)==g['floor_conditions'][mask]['merged']['k']
  assert dict(collections.Counter(''.join(map(lambda x:str(int(x)),v))for v in vals))==g['truth'];checked+=1;discordant+=ct[1]+ct[2]
 # Independently aggregate selected-attribution algebra and finite-graph decisions.
 attrs=list(rows(G/'attribution.jsonl'));a=read(D/'ATTRIBUTION.json');assert len(attrs)==a['n'];coverage=collections.Counter(r['study']+'/'+r['id']for r in attrs);assert coverage==a['coverage']
 for r in attrs:
  assert r['raw_closures']-r['merged_closures']==r['parallel_self_retrace_closures']+r['nondegenerate_multiplicity_excess']-r['merged_walks_without_raw_cover']
  assert r['same_graph_under_union_resegmentation']
 for s,rr in by.items():
  for r in rr:
   if r['CMm5']or r['CM5F']!=r['CMm5']:assert any(x['study']==s and x['id']==r['id']and x['trial']==r['trial']for x in attrs)
 # Preserve authenticated historical scientific inputs, including all bulk bytes.
 pins=read(D/'INPUT_PINS.json');after=[]
 for p in pins['bulk']+pins['committed']:
  path=pathlib.Path(p['path']);h=sha(path);assert h==p['sha256']and path.stat().st_size==p['bytes'];after.append(dict(path=p['path'],sha256=h,bytes=path.stat().st_size))
 save('PRESERVATION.json',dict(status='UNCHANGED',files=after))
 save('VALIDATION.json',dict(status='PASS',canonical_empty_products=5,independent_group_tables=checked,discrepant_cells_summed_over_strata=discordant,attribution_packets=len(attrs),all_corner_and_discordant_selection_complete=True,closure_decomposition_identity=True,historical_inputs_unchanged=len(after),own_child_collection_control=read(G/'collect_control_0.watch.json'),startup_stalls=sum(read(p)['startup_stall']for p in G.glob('*.watch.json')),logic_fixes=1,second_unresolved_value_errors=0))
 clock('validation_checkpoint',groups=checked,attribution_packets=len(attrs))
if __name__=='__main__':main()
