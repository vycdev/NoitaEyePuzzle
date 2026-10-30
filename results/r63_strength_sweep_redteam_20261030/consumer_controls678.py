import copy,json,pathlib
from consumer678 import ARMS,FLOORS,consume
D=pathlib.Path(__file__).resolve().parent
rows=[]
for t in range(64):
 for idx,a in enumerate(ARMS):
  k=3+idx-1 if idx else 6
  rows.append({'trial':t,'id':a,'language':'en' if t%2==0 else 'fi','book':{'id':t%9},'hits':dict.fromkeys(FLOORS,True),'joint':True,'C5':(t<4 if idx==1 else 2<=t<7 if idx==2 else False),'S2':140-10*k,'E8':0.2,'doubles':0,'occupancies':[0.1]*5,'closure_status':'AT_LEAST','max_offsets':1})
p=D/'generated/control/synthetic_rows.jsonl';p.write_text(''.join(json.dumps(r)+'\n' for r in rows));rows=[json.loads(x) for x in p.open()]
z=consume(rows,64);assert z['slope']=={'mean_S2_per_k':-10.,'bootstrap95':[-10.,-10.]}
a=next(x for x in z['contrasts'] if x['a']=='R_4_3' and x['b']=='R_3_3' and x['metric']=='C5');assert a['mean']==1/64
constant=copy.deepcopy(rows)
for r in constant:r['S2']=50
assert consume(constant,64)['slope']=={'mean_S2_per_k':0.,'bootstrap95':[0.,0.]}
for broken in ([],rows[:-1],rows[:-1]+[rows[0]]):
 try:consume(broken,64,10);raise AssertionError('failed to reject bad allocation')
 except ValueError:pass
bad=copy.deepcopy(rows);bad[0]['E8']=None
assert consume(bad,64,10)['arms']['all']['K0']['undefined_E8']==1
(D/'CONSUMER_CONTROLS.json').write_text(json.dumps({'serialized_rows':len(rows),'replicates':10000,'slope_linear':z['slope'],'slope_constant':'0 [0, 0]','asymmetric_C5_gain':a['mean'],'empty_missing_duplicate_rejected':True,'undefined_E8_counted':True,'not_exercised':['actual writer statuses','signed per-block gain/loss and reversal list','full control-runner fault injection']},indent=2)+'\n');print('serialized consumer controls pass')
from consumer678 import paired_details,render
d=paired_details(rows)['R_4_3-R_3_3:C5'];assert len(d['gains'])==3 and len(d['losses'])==2 and len(d['ties'])==59
for status in ('FAILED_CONTROL','UNPOWERED_RUNTIME','DISCREPANCY'):
 o,m=render(status,[],64);assert o['summary'] is None and status in m
