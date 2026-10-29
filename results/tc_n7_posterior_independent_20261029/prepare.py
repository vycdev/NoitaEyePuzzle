#!/usr/bin/env python3
"""Authenticate only declared inputs, export ciphertext/framing, and test key combinatorics."""
import hashlib, json, itertools, math
from fractions import Fraction
from pathlib import Path
HERE=Path(__file__).resolve().parent
SRC=Path('/Users/vycdev/code/NoitaEyePuzzle-lane5/results/full_partition_scaling_20261029')
MODEL=SRC.parent/'differential_crib_solver_20261029/model.py'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
manifest={v['path']:v for v in json.loads((SRC/'GENERATED_MANIFEST.json').read_text())['files']}
seal=json.loads((SRC/'FINAL_CODE_SEAL.json').read_text())['files']
freeze=json.loads((SRC/'FREEZE.json').read_text())
assert sha(MODEL)==freeze['historical']['results/differential_crib_solver_20261029/model.py']
for name in ['PROTOCOL.json','POSTERIOR_PROTOCOL.json']:
 assert sha(SRC/name)==seal[name]
plan=json.loads((SRC/'POSTERIOR_SAMPLE_PLAN.json').read_text())
assert plan['samples']['7']==64
inputs=[]
for i in range(0,64,8):
 tag=197450000+i; name=f'generated/posterior/case{tag}.input'; p=SRC/name
 assert p.stat().st_size==manifest[name]['bytes'] and sha(p)==manifest[name]['sha256']
 lines=p.read_text().splitlines(); assert int(lines[0])==7 and len(lines)==10
 bodies=[]
 for line in lines[1:]:
  v=list(map(int,line.split())); assert v[0]==len(v)-1==52; bodies.append(v[1:])
 inputs.append({'index':i,'tag':tag,'n':7,'ciphertext':bodies})
out=HERE/'generated'/'ciphertexts.json'; out.write_text(json.dumps(inputs,separators=(',',':'))+'\n')
# Independent combinatorial enumeration: fixed read bank R={0,1,2}; one swap per letter.
n=7; R=set(range(3)); pairs=list(itertools.combinations(range(n),2)); counts=[0]*4
physical=0
for s in itertools.permutations(range(n)):
 k=sum(s[x] not in R for x in R); allowed=[]
 for a in range(3):
  valid=[]
  for x,y in pairs:
   t=list(range(n)); t[x],t[y]=t[y],t[x]
   if a not in {s[t[r]] for r in R}: valid.append((x,y))
  q=s.index(a); assert len(valid)==(4 if q in R else 18)
  allowed.append(valid)
 v=math.prod(map(len,allowed)); counts[k]+=v; physical+=v
formula=[math.factorial(3)*math.factorial(4)*math.comb(3,k)*math.comb(4,k)*4**(3-k)*18**k for k in range(4)]
assert counts==formula and physical==7225344
C=Fraction(15673386,10**9); total=Fraction()
for k in range(4): total += math.comb(3,k)*C**k*(1-C)**(3-k)
assert total==1
receipt={'status':'PASS','saved_input_count':len(inputs),'sample_plan_count':64,'selected_indices':list(range(0,64,8)), 'input_sha256':sha(out),'model_sha256':sha(MODEL),'pins':{name:sha(SRC/name) for name in ['PROTOCOL.json','POSTERIOR_PROTOCOL.json','POSTERIOR_SAMPLE_PLAN.json','POSTERIOR_MEMO_AMENDMENT.json','MEMO_EQUIVALENCE.json']},'input_manifest_sha256':{str(x['tag']):sha(SRC/f"generated/posterior/case{x['tag']}.input") for x in inputs},'fixed_bank_count_by_crossings':counts,'legal_key_count_fixed_bank':physical,'prefix_source_classes':54,'weighted_case_count':physical*54,'key_prior_normalization':str(total)}
(HERE/'PRECHECK.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
print(json.dumps(receipt,indent=2))
