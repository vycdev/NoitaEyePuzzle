import json,pathlib,copy
from reducers642 import returns,structure
import report642 as R
D=pathlib.Path(__file__).resolve().parent; G=D/'generated'
p=json.loads((G/'instrument.json').read_text());v=[]
for q in p:
 assert sum(map(len,q['S']))==1027 and len(q['S'])==9
 x=returns(q['S']);x.update(structure(q['S'],q['H']));v.append(x)
assert sum(v[0]['lag_counts'][:8])-sum(v[1]['lag_counts'][:8])==8
rows=[]
for t in range(32):
 for i,cell in enumerate(R.CELLS):
  z=copy.deepcopy(v[0 if i==0 else 1]);
  if i==2:
   z['lag_counts'][16:24]=[0]*8;z['S2']=sum(z['lag_counts'][:32]);z['E8']=sum(z['lag_counts'][:8])/z['S2'] if z['S2'] else None
  z.update(id=cell,trial=t,language='en' if t%2==0 else 'fi',book={'id':t%3},occ=[sum(z['lag_counts'][a:b])/sum(z['opportunities'][a:b]) if sum(z['opportunities'][a:b]) else None for a,b in R.EDGES],doubles=0,corner=False,ineligible=0,hidden_forks=0,selected_sites={},guard_sites={});rows.append(z)
R.writers(rows,G/'instrument_report');o=json.loads((G/'instrument_report/summary.json').read_text());assert o['K0_all']['occupancy'][0]['hits']-o['R10_all']['occupancy'][0]['hits']==128
assert o['K0_all']['S2_total']-o['R21_all']['S2_total'] == 256
for name,status in [('empty','EMPTY_INPUT'),('missing','MISSING_INPUT'),('failed','FAILED_CONTROL')]:
 R.writers([],G/('writer_'+name),status);assert json.loads((G/('writer_'+name)/'status.json').read_text())['status']==status
print(json.dumps({'packet_events_early_late':8,'serialized_blocks':32,'serialized_early_shift':128,'discovery_passages':[len(x['H']) for x in p],'writers':['empty','missing','FAILED_CONTROL']}))
