"""Exposed synthetic R power pilots. No Eye input or plaintext in search."""
from m1r1210_bp_sources import *
from m1r1210_bp_engine import call,ENGINE
from m1r1210_bp_selector import select
def plant(cfg,seed,lang,book,tag):
 ap=G/f'answers/{tag}.json';ip=G/f'inputs/packet_{tag}.json';mp=G/f'inputs/descriptor_{tag}.json';cfgsha=hashlib.sha256(json.dumps(cfg,sort_keys=True).encode()).hexdigest()
 if mp.exists():
  m=read(mp);assert (m['seed'],m['book'],m['language'],m['config_sha256'])==(seed,book,lang,cfgsha)
  if ap.exists()and ip.exists():assert pin(ip)==m['packet']and pin(ap)==m['answer'];return m
 # Resume never parses an answer. An interrupted preparation is regenerated
 # solely from frozen seeds/books, then checked against any existing opaque
 # byte commitments before missing files or the descriptor are completed.
 pt,prov=source_packet(lang,seed,book=book);key,sig=draw(seed,cfg);ct=encode(cfg,key,sig,pt);assert replay(cfg,key,sig,pt)==ct
 def ensure(path,value):
  b=(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
  if path.exists():assert hashlib.sha256(path.read_bytes()).hexdigest()==hashlib.sha256(b).hexdigest()
  else:write(path,value)
 ensure(ip,dict(ct=ct));ensure(ap,dict(config=cfg,key=key,sigma=sig,plaintext=pt,ciphertext=ct,seed=seed,book=book,language=lang,provenance=prov,packet_sha256=pin(ip)['sha256']))
 m=dict(answer=pin(ap),packet=pin(ip),seed=seed,book=book,language=lang,config_sha256=cfgsha);write(mp,m);return m
