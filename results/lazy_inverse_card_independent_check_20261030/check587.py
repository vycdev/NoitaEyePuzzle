import json
from pathlib import Path
from lazy587 import physical
from finalizer587 import classify
root=Path(__file__).parent; gen=root/'generated'; progress=json.loads((gen/'suite'/'progress.json').read_text());assert progress['status']=='COMPLETE'
rows=progress['rows'];assert len(rows)==12
for row in rows:
 t=row['tag'];p=gen/'suite'/f'{t}.0.raw';q=gen/'suite'/f'{t}.1.raw'
 assert sorted(p.read_text().splitlines())==sorted(q.read_text().splitlines()),t
assert sum(r['positive_classes'] for r in rows)==28
assert [r['tag'] for r in rows if r['positive_classes']==0]==[463000008,463000009]
pkt=json.loads((gen/'n11'/'packet587000000.input.json').read_text());run=json.loads((gen/'n11'/'587000000.output.json').read_text());assert run['positive_classes']>=1 and run['trace']
reads={(b,t) for b,row in enumerate(pkt['ciphertext']) for t in range(min(7,len(row)))}
for entry in run['trace']:
 observed=physical(pkt,entry['text'],entry['R'],entry['U']);expected=[]
 for b,(got,want) in enumerate(zip(observed,pkt['ciphertext'])):
  for t,(x,y) in enumerate(zip(got,want)):
   if x!=y:assert (b,t) not in reads;expected.append([b,t]);break
 assert expected==entry['added'];reads.update(tuple(x) for x in expected)
null=json.loads((gen/'n11'/'587000002.output.json').read_text());assert null['complete'] and null['positive_classes']==0
# Complete and incomplete are distinct finalization outcomes.
cases=[(True,True,1,'COMPLETE_POSITIVE'),(True,True,0,'COMPLETE_EMPTY'),(False,True,0,'INCOMPLETE'),(True,False,1,'DISCREPANCY')]
for i,(done,agree,classes,want) in enumerate(cases):
 p=gen/'controls'/f'rehearsal{i}.json';p.write_text(json.dumps(dict(done=done,agreement=agree,classes=classes))+'\n');x=json.loads(p.read_text());assert classify(**x)==want
out={'status':'PASS','tiny_complete':12,'positive_occurrences':28,'empty_nulls':2,'raw_key_sets_equal':12,'refinement_trace_records_replayed':len(run['trace']),'lazy_plant_status':'INCOMPLETE','lazy_plant_positive':run['positive_classes'],'lazy_null_status':'COMPLETE_EMPTY','serialized_finalizer_cases':len(cases)}
(root/'TINY_SUMMARY.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out))
