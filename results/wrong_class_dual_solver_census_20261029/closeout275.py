#!/usr/bin/env python3
import json,hashlib,datetime,os
from model235 import HERE,SRC
from cp275 import build
from sat235 import Encoder
G=HERE/'generated'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(name,x):(HERE/name).write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
rows=json.loads((G/'closed_case_table.json').read_text());r=rows[0];assert len(rows)==1 and r['case']==223001000 and r['backend']=='cp' and r['receipt']['status']=='TIMEOUT'
c=json.loads((SRC/'generated/case_223001000.json').read_text());m,dom,_,_=build(c['key'],c['ciphertext'],[c['truth']]);h=hashlib.sha256(str(m.proto).encode()).hexdigest();assert h==r['receipt']['meta']['sha256'];assert [len(x) for x in dom]==[225]*6
p=G/'223001000_sat.cnf';sat=None
if p.exists():
 e=Encoder(c['key'],c['ciphertext'],[c['truth']]);q=G/'223001000_sat.rebuilt.cnf';pins=e.export(q);assert pins['sha256']==sha(p);sat=pins
write('EXPLORATORY275.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'main_gate':'FAIL: CP pilot did not recover a previously catalogued wrong class','freeze275':'INVALIDATED: issued before exact known-class comparison','cp':{'case':223001000,'status':'UNKNOWN','search_limit_seconds':900,'elapsed_seconds':r['receipt']['wall_seconds'],'model_sha256':h,'regenerated':True},'sat':{'case':223001000,'status':'INTERRUPTED','solver_seconds':'not recorded','model_reconstruction':sat},'other_searches':'NOT RUN','sealed_full_census':False,'prior_numerical_comparison_performed':False})
files=[]
for root,dirs,names in os.walk(G):
 dirs.sort()
 for name in sorted(names):
  p=os.path.join(root,name)
  if os.path.isfile(p):
   from pathlib import Path
   p=Path(p);files.append({'path':str(p.relative_to(HERE)),'bytes':p.stat().st_size,'sha256':sha(p)})
write('GENERATED_MANIFEST275.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':files})
