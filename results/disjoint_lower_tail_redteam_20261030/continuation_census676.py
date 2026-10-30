import json,time
from rebuild676 import D,G,OLD,clock,save,load_packets
from census676 import measure,nullcheck
from physical676 import verify
from core652 import writers
from consumer676 import aggregations,boot,markdown,anatomy
clock('continuation_census_before');assert json.loads((D/'CONTINUATION_PILOT.json').read_text())['status']=='PASS';design=json.loads((D/'DESIGN.json').read_text());dest=G/'continuation';dest.mkdir(exist_ok=False);allrows=[];audit={}
for s,d in design.items():
 clock('continuation_census_'+s+'_before');t0=time.monotonic();prior={(r['trial'],r['id']):r for r in json.loads((OLD/'generated'/('rows_'+s+'.json')).read_text())};qs=list(load_packets(s));keys={(q['trial'],q['id']) for q in qs};expected={(t,a) for t in d['trials'] for a in d['arms']};assert len(keys)==len(qs) and keys==expected and all(not q.get('FAIL') for q in qs)
 rr=[];parents={};chars=nulls=0
 for q in qs:
  if q['control']:nullcheck(q,parents[q['trial'],q['parent_id']]);nulls+=1
  else:chars+=verify(q);parents[q['trial'],q['id']]=q
  r=measure(q,s);old=prior[q['trial'],q['id']]
  if r!=old:
   save('CONTINUATION_DISCREPANCY.json',{'study':s,'trial':q['trial'],'arm':q['id'],'fields':[k for k in r if r[k]!=old.get(k)]});raise AssertionError('scientific row mismatch')
  rr.append(r)
 (dest/f'rows_{s}.json').write_text(json.dumps(rr,sort_keys=True,separators=(',',':'))+'\n');allrows.extend(rr);audit[s]={'rows':len(rr),'physical_characters':chars,'nulls':nulls,'seconds':time.monotonic()-t0,'all_graphs_floors_geometry_match':True};clock('continuation_census_'+s+'_checkpoint')
assert len(allrows)==2176
ref,rb=writers(allrows,design,dest/'report',reps=2000);ref=json.loads(json.dumps(ref));own=json.loads(json.dumps(aggregations(allrows,design)));ob=boot(allrows,design);assert own==ref and ob==rb and markdown(own)==(dest/'report/TABLE.md').read_text()
for s,d in design.items():
 assert own[s]==json.loads((OLD/f'TABLES_{s}.json').read_text()) and ob['studies'][s]==json.loads((OLD/f'CONTRASTS_{s}.json').read_text())
 ja={a:anatomy([r for r in allrows if r['study']==s and r['id']==a and r['floors']['J5']]) for a in d['arms']};assert json.loads(json.dumps(ja))==json.loads((OLD/f'ANATOMY_JOINT_{s}.json').read_text())
(dest/'independent_tables.json').write_text(json.dumps(own,sort_keys=True,indent=2)+'\n');(dest/'independent_bootstrap.json').write_text(json.dumps(ob,sort_keys=True,indent=2)+'\n');(dest/'independent_table.md').write_text(markdown(own))
save('CONTINUATION_CENSUS.json',{'status':'PASS_VALIDATION_PENDING','studies':audit,'rows':len(allrows),'scientific_and_report_comparison':'all fields equal to 652','note':'Rerun after independent-consumer pilot; previous out-of-order census retained.'});clock('continuation_census_checkpoint')
