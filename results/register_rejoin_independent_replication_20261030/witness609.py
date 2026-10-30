import json,subprocess
import independent609 as x
D=json.loads((x.G/'domain.json').read_text()); W=json.loads(subprocess.check_output(['git','show','006ebf1a:results/delayed_register_rejoin_census_20261030/WITNESSES.json']))
for name,w in W.items():
 m=w['machine']; a=[p[0] for p in w['paired_word']]; b=[p[1] for p in w['paired_word']]
 states,outputs=x.trace(m,a,b)
 assert states==[w['left']['states'],w['right']['states']] and outputs==[w['left']['outputs'],w['right']['outputs']],name
 assert x.reachable(m['transitions']) and x.observable(m['outputs'],m['transitions'])
 assert any(q['cell']==w['cell'] and q['outputs']==m['outputs'] and q['transitions']==m['transitions'] for q in D['machines']),name
 K=next((i for i in range(1,len(states[0])) if states[0][i]==states[1][i]),None)
 R=next((i for i in range(1,len(outputs[0])) if outputs[0][i]==outputs[1][i]),None)
 mode,k,r=name.split(':'); k=k[2:]; r=r[2:]
 assert (str(K) if K else 'inf')==k,name
 if mode=='D' and K and R is None: R=K
 assert (str(R) if R else 'inf')==r,name
x.dump('historical_witness_audit.json',{'witnesses':len(W),'physical_traces_and_legal_tables':'pass'})
print('historical witnesses PASS',len(W))
