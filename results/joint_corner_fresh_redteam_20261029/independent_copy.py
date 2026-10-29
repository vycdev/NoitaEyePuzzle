"""Independent last-writer provenance and value audit."""
import json,sys
p=sys.argv[1];n=0
with open(p) as f:
 for line in f:
  x=json.loads(line);locations={};lengths=list(map(len,x['pt']))
  for event in x['events']:
   i=event['body'];start=event['at']
   for k,value in enumerate(event['tokens']):locations[i,start+k]=value
  before=len(locations)
  for edit in x['edits']:
   for i in edit['members']:
    for pos in range(edit['at'],edit['at']+edit['L']):locations.pop((i,pos),None)
  assert before==x['copy_before'] and len(locations)==x['copy_tokens']
  assert all(x['pt'][i][t]==v for (i,t),v in locations.items())
  n+=1
assert n==384
print(json.dumps({'status':'PASS','packets':n,'copy_provenance':'independent last-writer dictionary; surviving destination values checked'}))
