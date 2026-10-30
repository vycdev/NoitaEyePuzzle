"""Run production finalizer on a ciphertext-only JSONL stream."""
import json,sys,time
from pathlib import Path
from pipeline import finalize
src,dst,deadline=sys.argv[1:];start=time.monotonic()
with open(src) as f:packets=[json.loads(s) for s in f]
assert all(set(x)=={'id','S','seed'} for x in packets)
ids=[str(i) for i in range(len(packets))]
result=finalize(Path(dst),packets,ids,deadline=float(deadline))
print(json.dumps({'elapsed_seconds':time.monotonic()-start,**result}),flush=True)
if result['status']!='SUCCESS':sys.exit(1)
