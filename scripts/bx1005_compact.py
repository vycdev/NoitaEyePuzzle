"""Whitespace-only compaction of numeric vectors in three owned receipts."""
from bx1005_common import *
def encode(x,depth=0):
 pad='  '*depth;child='  '*(depth+1)
 if isinstance(x,list):
  if not x or all(isinstance(v,(int,float,bool))or v is None for v in x):return json.dumps(x,separators=(',',':'))
  return '[\n'+',\n'.join(child+encode(v,depth+1)for v in x)+'\n'+pad+']'
 if isinstance(x,dict):
  return '{\n'+',\n'.join(child+json.dumps(k)+': '+encode(v,depth+1)for k,v in sorted(x.items()))+'\n'+pad+'}' if x else '{}'
 return json.dumps(x,allow_nan=False)
def main():
 rows=[]
 for n in ['REPLAY1005.json','PILOT1005.json','BRIDGE_LENGTHS1005.json']:
  p=R/n;before=p.read_bytes();obj=json.loads(before);after=(encode(obj)+'\n').encode();assert json.loads(after)==obj
  p.write_bytes(after);rows.append(dict(path=n,before_sha256=hashlib.sha256(before).hexdigest(),after_sha256=sha(p),before_bytes=len(before),after_bytes=len(after),json_values_identical=True))
 write(R/'COMPACT_RECEIPTS1005.json',dict(whitespace_only=True,rows=rows,frozen_protocol_and_all_generated_raw_outputs_unchanged=True))
if __name__=='__main__':main()
