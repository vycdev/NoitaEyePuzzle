#!/usr/bin/env python3
import json,itertools,time,datetime,hashlib,os,subprocess
from model235 import HERE,SRC,actions,canonical,key_with_pairs,replay
from routes275 import process,audit,g

def move(i,p):return p[1] if i==p[0] else p[0] if i==p[1] else i
pins=json.loads((HERE/'INPUT_PINS.json').read_text());independent=[]
for i in (223001000,223001001,223001002,223001003):
 path=SRC/f'generated/case_{i}.json';b=path.read_bytes();assert hashlib.sha256(b).hexdigest()==pins[f'generated/case_{i}.json']['sha256'];c=json.loads(b);k=key_with_pairs(c['key'],c['key']['pairs']);assert replay(k,c['truth'])==c['ciphertext'];n=k['n'];P=list(itertools.combinations(range(n),2));products={tuple(move(move(j,q),p) for j in range(n)) for p in P for q in P};sizes=[]
 for a in range(k['a']):
  expected={tuple(k['S'][v] for v in t) for t in products if k['read'][a] not in [k['S'][t[r]] for r in k['read']]};actual=actions(n,k['S'],k['read'],a);assert expected=={p for p,_ in actual} and len(expected)==225;sizes.append(len(expected))
 independent.append({'case':i,'products':len(products),'domain_sizes':sizes,'replay':True})
(HERE/'DOMAINS275.json').write_text(json.dumps(independent,indent=2)+'\n')
results=[]
for i in (223000000,223000002):
 for backend in ('cp','sat'):
  z=process(i,backend,60);v=audit(i,backend,z);expect='WITNESS' if i==223000000 else ('UNSAT_UNVERIFIED' if backend=='cp' else 'CERTIFIED_ZERO');assert v['status']==expect,(i,backend,z,v);assert z['raw']['solver_seconds']<=60
  results.append({'case':i,'backend':backend,'receipt':z,'audit':v})
# Negative-path tests call the actual worker/auditor; retain synthetic receipts.
positive=results[0]['receipt'];case=223000000;tests={}
tests['missing_receipt']=audit(case,'cp',None)['status']=='ERROR'
tests['truncated_receipt']=audit(case,'cp',{'status':'COMPLETE'})['status']=='ERROR'
tests['timeout']=audit(case,'cp',{'status':'TIMEOUT'})['status']=='UNKNOWN'
tests['interruption']=audit(case,'cp',{'status':'ERROR','reason':'interrupted'})['status']=='ERROR'
try:process(case,'cp',1);tests['duplicate']=False
except ValueError:tests['duplicate']=True
r=json.loads(json.dumps(positive));r['raw']['plaintext'][0][0]=(r['raw']['plaintext'][0][0]+1)%4;tests['invalid_witness']=audit(case,'cp',r)['status']=='ERROR'
c=json.loads((SRC/f'generated/case_{case}.json').read_text());r=json.loads(json.dumps(positive));r['raw']['pairs']=c['key']['pairs'];r['raw']['plaintext']=c['truth'];tests['class_equivalent']=audit(case,'cp',r)['status']=='ERROR'
p=g/f'{case}_cp.model';orig=p.read_bytes();p.write_bytes(orig+b'altered');r=json.loads(json.dumps(positive));r['meta']['sha256']=hashlib.sha256(p.read_bytes()).hexdigest();r['raw']['model_sha256']=r['meta']['sha256'];tests['altered_model_rehashed']=audit(case,'cp',r)['status']=='ERROR';p.write_bytes(orig)
zero=results[3]['receipt'];p=g/'223000002_sat.proof';orig=p.read_bytes()
for name,data in [('invalid_proof',b'BAD\n'),('truncated_proof',b'')]:
 p.write_bytes(data);r=json.loads(json.dumps(zero));r['raw']['proof_sha256']=hashlib.sha256(data).hexdigest();tests[name]=audit(223000002,'sat',r)['status']=='UNSAT_UNVERIFIED'
p.write_bytes(orig)
r=json.loads(json.dumps(positive));r['raw']['status']='UNSAT';tests['false_zero']=audit(case,'cp',r)['status']=='UNSAT_UNVERIFIED'
assert all(tests.values()),tests
# Keep compact statuses only, witnesses remain in ignored files.
out={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'pilot':[{'case':x['case'],'backend':x['backend'],'solver_status':x['receipt']['raw']['status'],'solver_seconds':x['receipt']['raw']['solver_seconds'],'audit':x['audit'],'model_sha256':x['receipt']['meta']['sha256']} for x in results],'tests':tests,'domain_replays':independent}
(HERE/'BARRIERS275.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
