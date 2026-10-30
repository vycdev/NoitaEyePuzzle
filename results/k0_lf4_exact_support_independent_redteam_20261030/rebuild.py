#!/usr/bin/env python3
import hashlib,json,os,pathlib,subprocess,sys,time
from audit import reduce
from finalize import render
P=pathlib.Path(__file__).parent; G=P/'generated';out=pathlib.Path(sys.argv[1]);mode=sys.argv[2];out.mkdir(parents=True,exist_ok=False)
start=time.monotonic(); manifest={}
for n in (5,6) if mode=='full' else (6,):
 args=[str(G/'census'),str(n),str(out)] + ([] if mode=='full' else ['128'])
 t=time.monotonic();subprocess.run(args,check=True);print('enumeration',n,time.monotonic()-t,flush=True)
 t=time.monotonic();report=reduce(out,n);(out/f'report{n}.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');(out/f'table{n}.md').write_text(render(n,report,mode=='full'));print('validation',n,time.monotonic()-t,flush=True)
for f in sorted(out.iterdir()):manifest[f.name]=hashlib.sha256(f.read_bytes()).hexdigest()
(out/'manifest.json').write_text(json.dumps(manifest,sort_keys=True,indent=2)+'\n')
print('total',time.monotonic()-start,flush=True)
