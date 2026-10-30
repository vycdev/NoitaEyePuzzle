import json,pathlib,hashlib,itertools,time
import redteam as R,consumer657 as C
P=R.P;G=R.G
R.clock('independent_consumer_start')
packets=R.load();inventory=[{'study':p['study'],'id':p['id'],'trial':p['trial'],'language':p['language']} for p in packets]
(G/'inventory.json').write_text(json.dumps(inventory,sort_keys=True)+'\n')
C.consume(G/'intervals.jsonl',G/'inventory.json',G/'consumer_rebuilt.json');actual=json.loads((G/'consumer_rebuilt.json').read_text());assert actual==json.loads((G/'census.json').read_text());C.table(actual,P/'TABLE.md');R.save('CENSUS.json',actual)
# Exercise the very same external consumer for every outcome.
test=G/'consumer_tests';test.mkdir(exist_ok=True)
(test/'empty').write_text('');(test/'inventory').write_text(json.dumps([{'study':'toy','id':'toy','language':'en'}])); (test/'positive').write_text(json.dumps({'study':'toy','family':'toy','language':'en','pair':['E1','W1'],'length':11})+'\n')
statuses={}
for st in ('PASS','DISCREPANCY','FAILED_CONTROL','BUDGET_STOP'):
 statuses[st]=C.consume(test/'positive',test/'inventory',test/(st+'.json'),st)['status']
statuses['EMPTY']=C.consume(test/'empty',test/'inventory',test/'empty.json')['status'];statuses['MISSING_INPUT']=C.consume(test/'absent',test/'inventory',test/'missing.json')['status']
assert all(k==v for k,v in statuses.items())
claims=[]
obs=json.loads((P/'OBSERVED.json').read_text())
for item in obs['traces']:
 rows=json.loads((G/item['file']).read_text());r=item['run']
 for t in rows:
  left=t['left'];right=t['right'];D=left['deck'];E=right['deck'];rel=t['relative'];assert [D[x] for x in rel]==E
  assert (D[left['effective']]==E[right['effective']])==(rel[right['effective']]==left['effective'])==t['output_equal']
  assert t['deck_equal']==(D==E)
  assert t['state_equal']==(D==E and left['history']==right['history'] and left['queue']==right['queue'] and left['last']==right['last'])
 if r['study']=='598':
  segment=rows[24:38];assert all(not x['left']['selected_guard'] and not x['right']['selected_guard'] and x['left']['raw']==x['left']['effective'] and x['right']['raw']==x['right']['effective'] for x in segment)
  assert all(x['source_equal'] and x['raw_equal'] and not x['deck_equal'] and len(x['fixed'])==62 for x in segment)
 else:
  segment=rows[28:39];assert all(len(x['fixed'])==64 for x in segment)
  assert rows[31]['left']['selected_guard'] and rows[31]['right']['selected_guard']
  assert rows[39]['source_equal'] and rows[39]['raw_equal'] and not rows[39]['output_equal']
 claims.append({'study':r['study'],'verified_ticks':len(rows),'suffix': [item['suffix_start'],item['suffix_end']],'deck_equal_suffix':item['deck_equal_suffix'],'complete_state_equal_suffix':item['state_equal_suffix']})
R.save('CONSUMER_VALIDATION.json',{'canonical_rebuild':'PASS','all_cells':len(actual['cells']),'status_writer':statuses,'guard_and_trace_checks':'PASS','traces':claims,'chronology':'Standalone consumer and keyed controls were added after an earlier main exposure, then rehearsed before the final pilot and full rerun. Earlier exposure remains a limitation.'})
R.clock('independent_consumer_complete')
