"""Regenerate public sources and synthetic packets, with ZERO Eye imports.

Resource receipts and historical solver return bytes are not regenerated; their
opaque commitments are preserved. This script never relaunches a gate or R call.
"""
from bm1203_models import *
from bm1203_sources import source_packet
import urllib.request

def main():
 out=G/'regenerated';out.mkdir(exist_ok=True);rows=[]
 for s in read(R/'SOURCES1203.json')['books']:
  p=ROOT/s['raw']['path']
  if not p.exists():p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(urllib.request.urlopen(s['url'],timeout=45).read())
  assert pin(p)==s['raw'],('PUBLIC_SOURCE_BYTES_CHANGED',s['book'])
  raw=p.read_text(encoding='utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);z=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert a and z
  bp=ROOT/s['body']['path'];body=raw[a.end():z.start()]
  if not bp.exists():bp.write_text(body)
  assert bp.read_text()==body and pin(bp)==s['body'];rows.append(dict(book=s['book'],source_exact=True))
 packets=[]
 for d in read(R/'SYNTHETIC_REPLAY_PLAN1203.json')['packets']:
  tag=d['tag'];cfg=next(c for c in read(R/'BASEMEM1203.json')['designs']if hashlib.sha256(json.dumps(c,sort_keys=True).encode()).hexdigest()==d['config_sha256'])
  pt,prov=source_packet(d['language'],d['seed'],book=d['book']);key,sig=draw(d['seed'],cfg);ct=encode(cfg,key,sig,pt);assert replay(cfg,key,sig,pt)==ct
  packet=out/(tag+'.packet.json');answer=out/(tag+'.answer.json');write(packet,dict(ct=ct));write(answer,dict(config=cfg,key=key,sigma=sig,plaintext=pt,ciphertext=ct,seed=d['seed'],book=d['book'],language=d['language'],provenance=prov,packet_sha256=pin(packet)['sha256']))
  assert pin(packet)['sha256']==d['packet']['sha256']and pin(answer)['sha256']==d['answer']['sha256'];packets.append(dict(seed=d['seed'],exact=True))
 print(json.dumps(dict(status='PASS',books=len(rows),packets=len(packets),Eye_imports=0,solver_calls=0)),flush=True)
if __name__=='__main__':main()
