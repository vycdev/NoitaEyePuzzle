"""Restore logical synthetic packets and traces only; no searches or old writes.

Public bodies are read from the exact1303 allowlist if present, otherwise
fetched from their frozen URLs and saved only under generated/tp1305/books/.
Optimizer traces/timings are hashed historical run artifacts, not regenerated.
"""
import os
os.environ['TP1305_REPLAY']='1'
from tp1305_stage0 import *

def putjson(path,data):
 raw=(json.dumps(data,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n').encode()
 if path.exists():assert path.read_bytes()==raw,('RESTORE_INPUT_BYTES_DIFFER',str(path))
 else:path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)

def restore():
 background();m=read(ROOT/'results/tcsync_1303_20261111/MATERIALS.json');stage=read(R/'STAGE0.json');bodies={}
 for b in m['books']:
  src=ROOT/b['body']['path'];dst=G/'books'/(b['body']['sha256']+'.txt')
  if src.exists():data=src.read_bytes()
  elif dst.exists():data=dst.read_bytes()
  else:
   import urllib.request
   raw=urllib.request.urlopen(urllib.request.Request(b['url'],headers={'User-Agent':'Mozilla/5.0 (frozen synthetic puzzle corpus restoration)'}),timeout=40).read().decode('utf-8-sig').replace('\r\n','\n').replace('\r','\n')
   if b['id'].startswith('PG:'):
    lo=re.search(r'\*\*\* START OF .*?\*\*\*',raw);hi=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert lo and hi;body=raw[lo.end():hi.start()]
   else:
    ps=[html.unescape(re.sub('<[^>]+>','',v)).strip() for v in re.findall(r'<p\b[^>]*>(.*?)</p>',raw,re.S)];body='\n\n'.join(v for v in ps if len(v)>160 and len(v.split())>25)+'\n'
   data=body.encode()
  assert hashlib.sha256(data).hexdigest()==b['body']['sha256'];dst.parent.mkdir(parents=True,exist_ok=True)
  if not dst.exists():dst.write_bytes(data)
  bodies[b['id']]=data.decode()
 for c in m['cases']:
  tag=c['tag'];n=c['p'];seed=c['metadata']['seed'];pt,draws=source(bodies[c['book']],seed);key,tries=keygen(seed+10**13,n)
  p=dict(n=n,a=27,readers=readers(n),language=c['language'],ciphertext=encrypt(pt,key,n),crib=pt);ans=dict(c['metadata'],plaintext=pt,key=key);marks,ct=trace(pt,key,n);assert ct==p['ciphertext'];row=next(v for v in stage['rows'] if v['tag']==tag)
  for role,data,expected in (('inputs',p,row['input']),('answers',ans,row['answer']),('outputs',marks,row['trace'])):
   path=ROOT/expected['path'];raw=(json.dumps(data,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n').encode();assert hashlib.sha256(raw).hexdigest()==expected['sha256']
   if path.exists():assert path.read_bytes()==raw
   else:path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
  for arm,pins in row['pinsets'].items():putjson(G/'inputs'/(tag+'_'+arm+'.json'),dict(p,partial_names={int(y):v for y,v in pins.items()}))
 if (R/'STAGE2.json').exists():
  for r in read(R/'STAGE2.json')['rows']:
   p=read(G/'inputs'/(r['tag']+'.json'))
   for mode in ('oracle','blind'):putjson(G/'inputs'/(r['tag']+'_expanded_'+mode+'.json'),dict(p,partial_names=r[mode]['pins']))
 if (R/'FULL_NAME_FREEZE.json').exists():
  for tag in read(R/'FULL_NAME_FREEZE.json')['cases']:
   p=read(G/'inputs'/(tag+'.json'));pos=inverse(read(G/'answers'/(tag+'.json'))['key']['q']);putjson(G/'inputs'/(tag+'_full_names.json'),dict(p,partial_names=dict(enumerate(pos))))
 print('PASS: six synthetic packets, answers and traces; all frozen arm inputs; zero searches and no historical writes.')
if __name__=='__main__':restore()
