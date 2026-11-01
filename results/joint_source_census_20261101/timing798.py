print('798_TIMING_ENTRY',flush=True)
from base798 import *
from production798 import *
from independent798 import check_measure,check_attribution,ind_aggregate
from sourcecheck798 import rebuild,BOOKS
from books798 import normalized
from controls798 import base,insert,fixture,full_chain
from budgetmodel798 import COUNTS,MODEL

def large_fixture():
 pt=base();text=[7,8,9]*30
 plan=insert(pt,[0,1,2],[31,32,33],text,0)+insert(pt,[3,4,5],[16,17,18],text,1)
 return fixture(SELECTED[0],pt,plan,[dict(at=10,end=100),dict(at=10,end=100)],798000300)

def run():
 tag=sys.argv[1];phase_start=time.monotonic();clock('stage1_'+tag+'_before')
 folder=G/('timing_'+tag)
 if tag=='empty':folder.mkdir(exist_ok=False)
 else:
  # The second timing explicitly uses populated storage. Outputs get distinct
  # names; source objects and identities remain the exact same frozen fifteen.
  folder.mkdir(exist_ok=False)
  for p in (G/'timing_empty').iterdir():
   if p.is_file():(folder/p.name).write_bytes(p.read_bytes())
 sources=list(rows(G/('pilot_'+tag+'_sources.jsonl')))
 assert len(sources)==COUNTS['historical_source_objects']==15
 old=list(rows(ROOT/'results/joint_source_filter_20261101/generated/pilot_sources.jsonl'))
 assert [(r['job'],r['source'],r['original_violations']) for r in sources]==[(r['job'],r['source'],r['original_violations']) for r in old]
 # Cold normalization/index startup is charged once in each actual Python
 # process that needs it. Do not amortize a process that is not persistent.
 from sourcecheck798 import re
 stamp=time.monotonic()
 for b in read(D/'INPUT_ALLOWLIST.json')['books']:
  text=normalized(b);matches=list(re.finditer(r'[^ ]+ *',text));BOOKS[b['book']]=([m.group() for m in matches],[m.start() for m in matches])
 book_setup=time.monotonic()-stamp
 obs=suffix=attrs=validation=measurement_validation=serialization=0.;measurements=[];records=[]
 for row in sources:
  q,j=row['source'],row['job'];stamp=time.monotonic();m=measure(q);obs+=time.monotonic()-stamp
  stamp=time.monotonic();assert check_measure(q,m);measurement_validation+=time.monotonic()-stamp
  m.update({k:j[k] for k in ['slot','ordinal','attempt']});measurements.append(m)
  if q['law'] in SELECTED:
   stamp=time.monotonic();assert rebuild(q);suffix+=time.monotonic()-stamp
   stamp=time.monotonic();aa=[attribute(q,s) for s in [0,3]];attrs+=time.monotonic()-stamp
   stamp=time.monotonic()
   for a in aa:check_attribution(q,a)
   validation+=time.monotonic()-stamp
   records.append(dict(law=q['law'],language=q['language'],book=q['book'],attribution=aa))
  stamp=time.monotonic();out=folder/'serialized_objects.jsonl'
  with out.open('a') as f:f.write(canon(m)+'\n')
  serialization+=time.monotonic()-stamp
 q=large_fixture();stamp=time.monotonic();large=[attribute(q,s) for s in [0,3]];large_attr=time.monotonic()-stamp
 stamp=time.monotonic()
 for a in large:check_attribution(q,a)
 large_validation=time.monotonic()-stamp
 assert all(a['full']['largest']>5 for a in large)
 stamp=time.monotonic();save('large_fixture.json',dict(q=q,attribution=large),folder);large_serialization=time.monotonic()-stamp
 # Time every actual join/finalizer/JSON/renderer/parser in empty substorage.
 stamp=time.monotonic();donors=donor_aggregate(records);donor_aggregation=time.monotonic()-stamp
 stamp=time.monotonic();joined=join(read(G/'pilot_proposals.json'),measurements);summary=aggregate(joined);assert summary==ind_aggregate(joined);join_seconds=time.monotonic()-stamp
 stamp=time.monotonic();renderer_rows=0
 for kind in SCHEMAS:
  value=donors if kind=='DONOR' else summary;text=render(kind,value);renderer_rows+=len(table_rows(kind,value));(folder/(kind+'.md')).write_text(text);validate_render(kind,text,value)
 save('roundtrip.json',dict(summary=summary,donors=donors,final=finalizer({'pass':True},summary,donors)),folder)
 renderer_seconds=time.monotonic()-stamp
 stamp=time.monotonic();full_chain(tag,read(G/'pilot_proposals.json'),measurements,donors,folder/'consumer');consumer=time.monotonic()-stamp
 watch=read(G/('pilot_node_'+tag+'_0.watch.json'));node=read(G/('pilot_'+tag+'_sources.jsonl.timing.json'))
 variable=sum(node[k] for k in ['warm_generation_seconds','warm_observation_seconds','serialization_seconds'])
 control_watch=read(G/'controlvalidate_0.watch.json')
 result=dict(tag=tag,input_source_objects=15,output_source_objects=len(measurements),selected_suffixes=len(records),historical_proposals=5,control_rows_per_fixture=24,large_fixture_shifts=2,node_variable_seconds=variable,node_generation_seconds=node['warm_generation_seconds'],node_observation_seconds=node['warm_observation_seconds'],node_serialization_seconds=node['serialization_seconds'],node_fixed_seconds=max(0.,watch['wall_seconds']-variable),python_fixed_seconds=.2,python_book_setup_seconds=book_setup,observation_seconds=obs,warm_suffix_seconds=suffix,historical_attribution_seconds=attrs,historical_validation_seconds=validation,large_attribution_seconds=large_attr,large_validation_seconds=large_validation,large_components=[dict(s=a['s'],largest=a['full']['largest'],R=a['full']['R'],J=a['full']['J'],M=a['full']['M']) for a in large],measurement_validation_seconds=measurement_validation,serialization_seconds=serialization,consumer_seconds=consumer,join_seconds=join_seconds,donor_aggregation_seconds=donor_aggregation,renderer_seconds=renderer_seconds,renderer_rows=renderer_rows,planning_seconds=read(G/'pilot_jobs_0.watch.json')['wall_seconds'],control_replay_seconds=control_watch['wall_seconds'],clock=clock('stage1_'+tag+'_after'))
 result['large_serialization_seconds']=large_serialization
 result['phase_seconds']=time.monotonic()-phase_start
 save('TIMING_'+tag.upper()+'.json',result);print(canon(result),flush=True)

if __name__=='__main__':run()
