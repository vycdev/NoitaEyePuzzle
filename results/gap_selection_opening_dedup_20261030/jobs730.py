import collections,json,run730 as R
result={}
for name,base,jobs,pkt in [('644',R.A,'generated/main/jobs.json','generated/main/packets.jsonl'),('703',R.B,'generated/main_packets.jobs.json','generated/main_packets.jsonl')]:
 js=json.loads((base/jobs).read_text()); expected=collections.Counter()
 for j in js:
  if name=='644':
   expected[j['trial'],j['id']]+=1
   if j['null']:expected[j['trial'],j['id']+'_NULL']+=1
  else:
   for k in ['WF11','K0']:
    expected[j['trial'],k]+=1
    if j['null']:expected[j['trial'],k+'_NULL']+=1
 actual=collections.Counter()
 with open(base/pkt) as f:
  for l in f:
   p=json.loads(l);actual[p['trial'],p['id']]+=1
 assert expected==actual and max(actual.values())==1
 bad=actual.copy();bad.pop(next(iter(bad)));assert bad!=expected
 bad=actual.copy();k=next(iter(bad));bad[(k[0],'FAKE')]+=bad.pop(k);assert bad!=expected
 result[name]={'jobs':len(js),'expected_and_actual_packets':sum(actual.values()),'exact_identifiers_and_roles':'pass','missing_and_wrong_role_mutants':'detected'}
R.dump('JOB_AUDIT.json',result)
