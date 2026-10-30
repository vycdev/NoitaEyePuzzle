#!/usr/bin/env python3
# Supplemental post-seal semantic fault checks, without changing frozen code.
import json
from rebuild import G,hashfile,verify
a,b,o=[G/x for x in ('tree_a','tree_b','tree_oracle')]
def test(root,file,mutate):
 p=root/'generated'/file if file.endswith('.json') else root/file
 m=root/'manifest.json'; old=p.read_bytes(); oldm=m.read_bytes()
 try:
  p.write_bytes(mutate(old))
  manifest=json.loads(oldm);manifest[file]={'sha256':hashfile(p),'bytes':p.stat().st_size};m.write_text(json.dumps(manifest,sort_keys=True,indent=2)+'\n')
  try:verify(a,b,o)
  except ValueError:return
  raise AssertionError('accepted '+file)
 finally:p.write_bytes(old);m.write_bytes(oldm)
def badcount(v):
 x=json.loads(v);x['maps']+=1
 return (json.dumps(x)+'\n').encode()
test(a,'N3A2.json',badcount)
test(b,'render.txt',lambda v:v+b'changed but rehashed\n')
print('valid JSON count fault and rehashed second-tree prose fault rejected')
