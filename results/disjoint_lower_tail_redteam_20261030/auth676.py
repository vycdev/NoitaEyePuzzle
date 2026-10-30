import json,hashlib,pathlib
from rebuild676 import OLD,save,clock
clock('authentication_before');a=json.loads((OLD/'INPUTS.json').read_text());results={}
for name,entries in [('definitions',a['definitions'])]+[(k,v['files']) for k,v in a['studies'].items()]:
 rows=[]
 for x in entries:
  p=pathlib.Path(x['path']);data=p.read_bytes();digest=hashlib.sha256(data).hexdigest();assert len(data)==x['bytes'] and digest==x['sha256'];rows.append({'path':str(p),'bytes':len(data),'sha256':digest})
 results[name]=rows
save('AUTH.json',{'source':'652 INPUTS exact listed pins','status':'PASS','files':results,'scope':'Archive file hashes and definition files; source-closure and identity audit separately recorded.'});clock('authentication_checkpoint')
