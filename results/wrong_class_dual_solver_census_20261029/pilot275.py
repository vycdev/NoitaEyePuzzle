#!/usr/bin/env python3
import json,time,sys,tempfile,datetime,hashlib,signal
from pathlib import Path
from model235 import SRC,HERE,canonical
from cp275 import run
from sat235 import Encoder
from pysat.solvers import Solver

tempfile.tempdir=str(HERE/'generated')
i=int(sys.argv[1]);backend=sys.argv[2];c=json.loads((SRC/f'generated/case_{i}.json').read_text());start=time.monotonic()
if backend=='cp':
 result=run(c['key'],c['ciphertext'],[c['truth']],seconds=60)
else:
 enc=Encoder(c['key'],c['ciphertext'],[c['truth']]);pins=enc.export(HERE/'generated'/f'pilot_{i}.cnf');build=time.monotonic()-start
 with Solver(name='cd195',bootstrap_with=enc.cnf.clauses,with_proof=True) as s:
  begin=time.monotonic();signal.signal(signal.SIGALRM, lambda *_: (_ for _ in ()).throw(TimeoutError("solver limit")));signal.alarm(60)
  try:sat=s.solve()
  finally:signal.alarm(0)
  elapsed=time.monotonic()-begin
  result={'status':'SAT' if sat else 'UNSAT','solver_seconds':elapsed,'model':pins,'domain_sizes':[len(x) for x in enc.dom]}
  if sat:
   key,rows=enc.decode(s.get_model());assert canonical(rows)!=canonical(c['truth']);result.update(pairs=key['pairs'],plaintext=rows)
  else:
   p=HERE/'generated'/f'pilot_{i}.proof';p.write_text('\n'.join(s.get_proof()+['0'])+'\n');result['proof_sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
 result['build_seconds']=build
result['total_seconds']=time.monotonic()-start;result['case']=i;result['backend']=backend;result['utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
(HERE/'generated'/f'pilot_{backend}_{i}.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k not in ('pairs','plaintext')}),flush=True)
