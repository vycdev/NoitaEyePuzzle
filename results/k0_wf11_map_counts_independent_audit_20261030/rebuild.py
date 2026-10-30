#!/usr/bin/env python3
import hashlib,json,os,shutil,subprocess,sys
from pathlib import Path
P=Path(__file__).resolve().parent; G=P/'generated'; CELLS=[(3,2),(4,2),(4,3),(5,2),(5,3)]
def hashfile(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def build(name):
 root=G/name
 if root.exists():shutil.rmtree(root)
 (root/'generated').mkdir(parents=True)
 shutil.copy(P/'audit.py',root/'audit.py')
 subprocess.run(['clang++','-O3','-std=c++17',str(P/'census.cpp'),'-o',str(root/'generated'/'census')],check=True)
 for n,a in CELLS:subprocess.run([str(root/'generated'/'census'),str(n),str(a),str(root/'generated'/f'N{n}A{a}')],check=True)
 for mode in ['wf','physical']:subprocess.run([sys.executable,str(root/'audit.py'),mode],check=True,stdout=subprocess.DEVNULL)
 files=[f'N{n}A{a}.{ext}' for n,a in CELLS for ext in ('json','bin')]+['wf.json','physical.json']
 obj={x:{'sha256':hashfile(root/'generated'/x),'bytes':(root/'generated'/x).stat().st_size} for x in files}
 summary={'cells':[json.loads((root/'generated'/f'N{n}A{a}.json').read_text()) for n,a in CELLS], 'wf':json.loads((root/'generated'/'wf.json').read_text()),'physical':json.loads((root/'generated'/'physical.json').read_text())}
 (root/'summary.json').write_text(json.dumps(summary,sort_keys=True,indent=2)+'\n')
 (root/'render.txt').write_text(render(summary))
 obj.update({x:{'sha256':hashfile(root/x),'bytes':(root/x).stat().st_size} for x in ('summary.json','render.txt')})
 (root/'manifest.json').write_text(json.dumps(obj,sort_keys=True,indent=2)+'\n')
 return root
def render(s):
 lines=['Independent census: named finite-word maps.']
 for x in s['cells']:lines.append(f"K0 N{x['N']} A{x['A']}: {x['representatives']} representatives, {x['maps']} maps, spectrum {json.dumps(x['spectrum'],sort_keys=True)}.")
 for x in s['wf']:lines.append(f"WF11 N{x['N']} A{x['A']}: {x['legal']} legal tuples, {x['distinct_signatures']} signatures.")
 return '\n'.join(lines)+'\n'
def verify(a,b,oracle):
 for root in (a,b):
  manifest=json.loads((root/'manifest.json').read_text()); reference=json.loads((oracle/'manifest.json').read_text())
  if manifest!=reference:raise ValueError('manifest differs from reconstruction')
  for f,entry in reference.items():
   p=root/f if f in ('summary.json','render.txt') else root/'generated'/f
   q=oracle/f if f in ('summary.json','render.txt') else oracle/'generated'/f
   if p.stat().st_size!=entry['bytes'] or hashfile(p)!=entry['sha256'] or p.read_bytes()!=q.read_bytes():raise ValueError('reconstruction mismatch: '+f)
  s=json.loads((root/'summary.json').read_text())
  if (root/'render.txt').read_text()!=render(s):raise ValueError('render mismatch')
 return True
def mutate_test(a,b,oracle):
 for file,offset in [('N3A2.bin',0),('N3A2.bin',8),('N3A2.bin',12),('N3A2.json',0),('render.txt',0)]:
  target=a/file if file=='render.txt' else a/'generated'/file
  old=target.read_bytes();m=a/'manifest.json';original=m.read_bytes()
  try:
   val=bytearray(old);val[offset]^=1;target.write_bytes(val)
   manifest=json.loads(original);manifest[file]={'sha256':hashfile(target),'bytes':len(val)};m.write_text(json.dumps(manifest,sort_keys=True,indent=2)+'\n')
   try:verify(a,b,oracle);raise AssertionError('accepted mutation '+file)
   except ValueError:pass
  finally:target.write_bytes(old);m.write_bytes(original)
 target=b/'render.txt';old=target.read_bytes()
 try:
  target.write_bytes(old+b'changed\n')
  try:verify(a,b,oracle);raise AssertionError('accepted changed second tree')
  except ValueError:pass
 finally:target.write_bytes(old)
if __name__=='__main__':
 if sys.argv[1]=='build':build(sys.argv[2])
 elif sys.argv[1]=='verify':
  a,b,o=[G/x for x in sys.argv[2:5]];assert verify(a,b,o);mutate_test(a,b,o);print('cross-tree byte/semantic reconstruction and six mutations: PASS')
