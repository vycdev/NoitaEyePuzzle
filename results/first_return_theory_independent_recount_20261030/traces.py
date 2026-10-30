#!/usr/bin/env python3
import itertools,json
from recount import GEN,BASE,digest,save,OUT
source=BASE/'marathon26_return_timing_20261030/THEORY.json'
keys=[(x['N'],x['key']) for x in json.loads(source.read_text())['counterexamples']]
path=GEN/'physical_traces.jsonl'
with path.open('w') as f:
 for N,key in keys:
  U=key['actions'];r=key['read'];
  for word in itertools.product(range(3),repeat=8):
   d=U[0][:];e=U[1][:];out=[]
   for a in word:
    out.append([d[r[a]],e[r[a]]]);d=[d[s] for s in U[a]];e=[e[s] for s in U[a]]
   f.write(json.dumps({'N':N,'word':word,'outputs':out},separators=(',',':'))+'\n')
save(OUT/'TRACE_RECEIPT.json',{'words':3*3**8,'ticks':3*8*3**8,'file':digest(path)})
