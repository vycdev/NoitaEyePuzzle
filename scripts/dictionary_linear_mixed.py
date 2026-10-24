"""Cheap four-coefficient mixed-feedback extensions of the same linear screen."""
import time,json
import dictionary_linear_depth as d
from datetime import datetime,timezone
D=d.np
protocol=dict(declared_utc=datetime.now(timezone.utc).isoformat(),families=[[3,1],[1,3]],coefficients='a0=1..82; every other coefficient0..82, common zero prehistory, same numeric c1..end, inclusive consecutive alphabet range.',same_input_sha256='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08',no_stream_or_plaintext_fit=True)
d.save('LINEAR_MIXED_EXTENSION.json',protocol)
raw=(d.ROOT/'data/derived/messages.json').read_bytes();assert d.hashlib.sha256(raw).hexdigest()==protocol['same_input_sha256'];rows=[v['values'][1:] for v in json.loads(raw)['messages'].values()];lens=D.array(list(map(len,rows)),D.int64);c=D.zeros((9,max(lens)),D.int64)
for i,x in enumerate(rows):c[i,:len(x)]=x
for w,f in protocol['families']:
 best=84;params=None;blocks=[];begin=time.monotonic();count=0
 for a0 in range(1,83):
  assert datetime.now(timezone.utc)<datetime(2026,10,23,21,30,11,tzinfo=timezone.utc)
  k,code,total=d.block(c,lens,w,f,a0,best);count+=int(total)
  if code>=0:best=int(k);params=d.unpack(a0,int(code),w,f)
  blocks.append(dict(a0=a0,incumbent=best,enumerated=int(total)))
  if a0%10==0:print(w,f,a0,best,time.monotonic()-begin,flush=True)
 a,b=params;k,at=d.evaluate(c,lens,D.array(a,D.int64),D.array(b,D.int64));assert k==best;result=dict(width=w,ciphertext_lags=f,minimum_K=best,plaintext_weights=a,ciphertext_weights=b,settings=count,witness_position=int(at),seconds=time.monotonic()-begin,a0_blocks=blocks);d.save('LINEAR_P%d_C%d.json'%(w,f),result);print(w,f,best,flush=True)
