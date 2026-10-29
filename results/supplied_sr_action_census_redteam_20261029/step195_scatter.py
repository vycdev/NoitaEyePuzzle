import json,pathlib,datetime
r=pathlib.Path('results/supplied_sr_action_census_redteam_20261029');g=r/'generated';packets=json.load(open(g/'packets.json'));ws=json.load(open(g/'census_witnesses.json'));selected=json.load(open(r/'SELECTED.json'))
# Deliberately keep the old deck separately to avoid using an in-place scatter.
def scatter(q,actions):
 k=q['key'];output=[]
 for p in q['pt']:
  deck=k['deck'][:];out=[]
  for a in p:
   out.append(deck[k['read'][a]]);inv=[0]*83
   for x,y in enumerate(actions[a]):inv[y]=x
   nxt=[0]*83
   for old in range(83):nxt[inv[old]]=deck[old]
   deck=nxt
  output.append(out)
 return output
for q in packets:assert scatter(q,q['key']['actions'])==q['S']
count=0
for key,items in ws.items():
 i,j=map(int,key.split('_'));q=packets[i];a=selected[i]['letters'][j]
 for witness in items.values():
  acts=q['key']['actions'][:];acts[a]=witness['action']; assert scatter(q,acts)==witness['ciphertext'];count+=1
(r/'SCATTER_VALIDATION.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'input_packets':len(packets),'witnesses':count,'all_match':True},indent=2)+'\n');print('input packets',len(packets),'witnesses',count)
