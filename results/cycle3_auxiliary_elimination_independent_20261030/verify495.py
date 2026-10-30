"""Validate a serialized pair by rebuilding CNFs and replaying its physical keys."""
import json,math
from pathlib import Path
from model495 import Encoding
from routes495 import sha,writecnf,unpack,audit

def validate(folder,expected,summary):
 p=json.loads((folder/'packet.json').read_text()); assert sha(folder/'packet.json')==expected['packet']; results=[]
 for arm in ('baseline','variant'):
  x=json.loads((folder/(arm+'.json')).read_text()); assert x['arm']==arm and x['packet_sha']==expected['packet']
  assert x['status'] in ('SAT','UNKNOWN','UNSAT_UNCERTIFIED') and x['cap']==180 and 0<=x['total']<=182
  if x['status']=='SAT':
   e=Encoding(p,arm=='variant'); tmp=folder/('verify_'+arm+'.cnf');writecnf(e,tmp)
   assert sha(tmp)==x['cnf_sha'] and (e.top,len(e.cnf),e.rows,e.observations)==(x['variables'],x['clauses'],x['rows'],x['observations'])
   assert x['valid'] is True and audit(p,unpack(x['key']))
   assert all(isinstance(x[t],(int,float)) and 0<=x[t]<=x['total'] for t in ('build','write','load','search','extract','audit'))
  else:assert not x.get('key')
  results.append(x)
 assert summary==summarize(results)
 return True
def summarize(pair):
 b,v=pair
 return f"baseline {b['status']} {b['total']:.3f}s; variant {v['status']} {v['total']:.3f}s"
