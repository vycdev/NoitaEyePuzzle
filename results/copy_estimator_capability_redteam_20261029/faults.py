import copy,json
from pathlib import Path
from audit import check
from selector import graph,bfs
from direct import direct
from selector import hits
P=Path(__file__).parent
with open(P/'generated/pilot_packets.jsonl') as f:
 z=next(json.loads(x) for x in f if json.loads(x)['c']==1)
for field in ('parent','quota','key'):
 x=copy.deepcopy(z)
 if field=='parent':x['copy_events'][0]['source_body']=x['copy_events'][0]['body']
 if field=='quota':x['K']+=1
 if field=='key':x['key']['actions'][0][0]=x['key']['actions'][0][1]
 try:check(x)
 except (AssertionError,ValueError):pass
 else:raise AssertionError('missed '+field)
a=list(range(8))*5;b=[x+20 for x in a]
assert set(hits([a,b]))==direct([a,b])
H=[(0,1,0,0,4),(1,2,0,0,4),(0,2,0,0,4)]
assert graph([4]*3,H)==bfs([4]*3,H)
assert graph([4]*3,H[:-1]+[(0,2,0,1,3)])!=bfs([4]*3,H)
print('PASS corrupt parent/quota/key, altered edge, direct maximal-window fixture')
