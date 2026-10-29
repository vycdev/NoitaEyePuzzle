#!/usr/bin/env python3
import collections,hashlib,json,pathlib,time
import rebuild
ROOT=pathlib.Path(__file__).resolve().parents[2]
DATA=ROOT/'results/same_offset_chart_census_20261029/INPUTS.json'
P=json.loads(DATA.read_text())
SPEC=[('TB3',0,'TB3'),('TB6',0,'TB6'),('141',1,'TB3'),('O3',2,'O3'),('Q4',3,'Q4'),('TS4',4,'TS4')]
def digest(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1048576),b''): h.update(b)
 return h.hexdigest()
def main():
 start=time.monotonic(); records={}; manifests={}
 for x in P['pins']:
  p=pathlib.Path(x['path']); assert p.stat().st_size==x['bytes'] and digest(p)==x['sha256']
  m=p.parent.parent/'GENERATED_MANIFEST.json'; j=json.loads(m.read_text()); rows=[z for z in j['files'] if z['path']==str(p)]
  assert len(rows)==1 and rows[0]['sha256']==x['sha256'] and rows[0]['bytes']==x['bytes']
  manifests[str(m)]=digest(m)
 for name,idx,ident in SPEC:
  out=[]
  with open(P['pins'][idx]['path']) as f:
   for line in f:
    x=json.loads(line)
    if x['id']==ident and not x.get('control',False): out.append(x)
    if len(out)==64: break
  expected=P['identities'][name];assert len(out)==len(expected)==64
  for a,b in zip(out,expected):
   assert all(a[k]==b[k] for k in ('trial','stage','language','book','source_hash','key_hash'))
  assert collections.Counter(x['language'] for x in out)=={'en':32,'fi':32}
  records[name]=out
 print(json.dumps({'files':5,'manifests':manifests,'identities':sum(map(len,records.values())),'elapsed_seconds':time.monotonic()-start},indent=2))
if __name__=='__main__':main()
