#!/usr/bin/env python3
# Post-freeze repair rehearsal, using disjoint seeds; cannot retroactively authorize main.
import json,time
import experiment as e

e.clock('before late rehearsal')
rows=[]
for seed in range(308000020,308000028):
 base,key=e.plant(8,3,seed)
 for mode in ('K0','LF4'):
  p=e.packet(base,key,mode);pn=f'late_packet_{seed}_{mode}.json';on=f'late_output_{seed}_{mode}.json';e.dump(e.G/pn,p);p=json.loads((e.G/pn).read_text())
  result=e.solve(p,30,35) if seed==308000020 else {'status':('UNKNOWN' if seed%2 else 'UNSAT_UNCERTIFIED')}
  e.dump(e.G/on,result);rows.append({'seed':seed,'mode':mode,'packet':pn,'output':on,'hash':e.digest(e.G/on)})
seal=e.G/'late_seal.json';e.dump(seal,{'rows':rows});rows=json.loads(seal.read_text())['rows'];a=e.rebuild(rows);b=e.rebuild(json.loads(seal.read_text())['rows'])
for x,y in zip(a,b):
 assert {k:v for k,v in x.items() if k!='validation_s'}=={k:v for k,v in y.items() if k!='validation_s'}
 p=json.loads((e.G/x['packet']).read_text());base,key=e.plant(p['n'],len(p['reads']),x['seed']);assert e.packet(base,key,x['mode'])==p
 output=json.loads((e.G/x['output']).read_text())
 if x['verification']=='VALID':
  assert e.audit(p,output['key']);x['exact_key']=output['key']==key;x['guard_activations']=sum(map(sum,e.gather(p,output['key'],True)[1]));x['ticks']=sum(map(len,p['words']))
 else:assert x['verification'] in ('UNKNOWN','UNSAT_UNCERTIFIED')
e.dump(e.ROOT/'LATE_REHEARSAL.json',{'post_freeze':True,'purpose':'exercise missed branches; cannot repair sequencing','sat':sum(x['verification']=='VALID' for x in a),'unknown':sum(x['verification']=='UNKNOWN' for x in a),'unsat':sum(x['verification']=='UNSAT_UNCERTIFIED' for x in a),'seed_replays':len(a),'clean_rebuilds':2,'rows':a});e.clock('late rehearsal checkpoint')
