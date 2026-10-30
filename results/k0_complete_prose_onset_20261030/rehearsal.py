import json,random,copy,hashlib
from pathlib import Path
from instrument import direct,inverse,calc,compare,valid
O=Path(__file__).resolve().parent
k={'deck':list(range(8)),'read':[0,4],'actions':[[1,2,3,4,5,6,7,0],[2,3,4,1,5,6,7,0]]}
assert all(k['actions'][a][r]!=k['read'][a] for a in range(2) for r in k['read'])
def pair(a,b):
 out=direct([a,b],k);assert inverse([a,b],k)==out and inverse(out,k,True)==[a,b]
 assert all(all(x!=y for x,y in zip(s,s[1:])) for s in out)
 d=list(range(8));r=[]
 for t,(x,y) in enumerate(zip(a,b)):
  if t:r.append(int(d[k['read'][y]]==k['read'][x]))
  inv=[0]*8
  for i,v in enumerate(k['actions'][x]):inv[v]=i
  d=[inv[d[v]] for v in k['actions'][y]]
 assert r==[int(x==y) for x,y in zip(out[0][1:],out[1][1:])]
 return r
assert pair([0]+[0]*8,[1]+[0]*8)==[0,0,0,0,1,1,1,1]
rows=[];jobs=[]
for g in range(8):
 lang='en' if g<4 else 'fi';jobs.append({'trial':g,'language':lang,'book_id':g});randomizer=random.Random(519300000+g)
 a=[];b=[]
 for i in range(9):
  for j in range(i+1,9):
   positive=pair([0]+[0]*64,[1]+[0]*64)
   aa=[randomizer.randrange(2) for _ in range(65)];bb=aa.copy();bb[0]=1-aa[0]
   control=pair(aa,bb)
   a.append({'i':i,'j':j,'end':0,'hits':positive});b.append({'i':i,'j':j,'end':0,'hits':control})
 for arm,pairs in [('NAT',a),('UNIFORM_PARTITION',b)]:rows.append({'trial':g,'language':lang,'book_id':g,'arm':arm,'pairs':pairs})
valid(rows,jobs);c=compare(rows);assert c['contrasts']['intervals'][1]['lower']>0
# Recurrent hits remain in occupancy, but leave first-event risk; truncated pairs censor.
r={'pairs':[{'hits':[1,1,0]} for _ in range(36)]};z=calc([r]);assert z['bins'][0]['hits']==72 and z['bins'][0]['events']==36 and z['bins'][0]['risk']==36
r={'pairs':[{'hits':[0]*32+[1]} for _ in range(36)]};z=calc([r]);assert z['S2']==0 and z['E8'] is None and z['H'] is None and z['bins'][4]['hits']==36
for mutant in (rows[:-1],rows+[rows[0]]):
 try:valid(mutant,jobs);raise AssertionError('accepted bad identities')
 except AssertionError as e:
  if str(e)=='accepted bad identities':raise
bad=copy.deepcopy(rows);bad[0]['book_id']=-1
try:valid(bad,jobs);raise AssertionError('accepted wrong book')
except AssertionError as e:
 if str(e)=='accepted wrong book':raise
# The consumer recomputes every summary from serialized records, even if rehashed.
serialized=json.dumps({'rows':rows,'comparison':c},sort_keys=True);parsed=json.loads(serialized);assert compare(parsed['rows'])==parsed['comparison']
parsed['comparison']['contrasts']['NAT']+=1;hashlib.sha256(json.dumps(parsed,sort_keys=True).encode()).hexdigest();assert compare(parsed['rows'])!=parsed['comparison']
print(json.dumps({'status':'PASS','fixture':c['contrasts'],'recurrent_censor_and_zero':True,'duplicate_missing_wrong_book':True,'rehashed_summary_rejected':True},sort_keys=True))
from report import render
report=render({'rows':rows,'comparison':c},jobs)
assert report==render(json.loads(json.dumps({'rows':rows,'comparison':c})),json.loads(json.dumps(jobs)))
mutant=copy.deepcopy(c);mutant['contrasts']['paired_change']+=1
try:render({'rows':rows,'comparison':mutant},jobs);raise AssertionError('accepted rehashed comparison')
except AssertionError as e:
 if str(e)=='accepted rehashed comparison':raise
assert report.replace('Canonical K0-NAT','changed K0-NAT',1)!=render({'rows':rows,'comparison':c},jobs)
reversed_key=copy.deepcopy(k);reversed_key['actions']=[list(reversed(x)) for x in k['actions']]
assert direct([[0]+[0]*8,[1]+[0]*8],reversed_key)!=direct([[0]+[0]*8,[1]+[0]*8],k)
