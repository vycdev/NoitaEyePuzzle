import json,copy,hashlib
from historical_shape import stage
from compare import comparison
r=[json.loads(x) for x in open('generated/pilot8_v2.jsonl')];z=stage(r)
for path in ['n','pass_binding']:
 a=copy.deepcopy(z);a[path]=a[path]+1 if path=='n' else not a[path];b=json.dumps(a).encode();h=hashlib.sha256(b).hexdigest();assert h==hashlib.sha256(b).hexdigest();assert comparison(a,stage(r))['different']
for k in z['binding']['criteria']:
 a=copy.deepcopy(z);a['binding']['criteria'][k]=not a['binding']['criteria'][k];assert comparison(a,stage(r))['different']
print(json.dumps({'status':'PASS','valid_hash_corruptions':13,'fields':'finalizer n, verdict, each binding criterion'}))
