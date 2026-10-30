import datetime,json,pathlib
from audit import OLD,loadlines
from independent import measure
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';rows={(r['trial'],r['id']):r for r in loadlines(G/'main_rows.jsonl')};regen=loadlines(G/'seed_replay_main/packets.jsonl');bad=[]
for p in regen:
 if measure(p)!=rows[p['trial'],p['id']]:bad.append([p['trial'],p['id']])
assert not bad
packets=loadlines(OLD/'generated/main/packets.jsonl');results=[]
for delay in range(1,6):
 k=next(p['key'] for p in packets if p['id']==f'R_6_{delay}');decks=[k['deck'][:],k['deck'][:]];queues=[[None]*delay for _ in range(2)];last=[None,None];sigma=None;checks=0
 for tick in range(401):
  values=[0,1] if tick==0 else [tick%len(k['read'])]*2
  if tick>=delay+1:
   assert queues[0]==queues[1];current={a:b for a,b in zip(*decks)}
   if sigma is None:sigma=current
   assert current==sigma
  emitted=[]
  for j in range(2):
   shift=sum(a+1 for a in queues[j] if a is not None);site=2*((values[j]+shift)%41);card=decks[j][site]
   assert card!=last[j];emitted.append(card);old=queues[j].pop(0);update=k['S'] if old is None else k['actions'][old];decks[j]=[decks[j][i] for i in update];queues[j].append(values[j]);last[j]=card
  if sigma is not None:assert emitted[1]==sigma[emitted[0]];checks+=1
 results.append({'delay':delay,'common_suffix_checked_emissions':checks,'status':'PASS'})
out={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'regenerated_packet_rows':len(regen),'regenerated_row_disagreements':bad,'covariance':results,'status':'PASS'};(D/'POST_AUDIT_CHECKPOINT.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
