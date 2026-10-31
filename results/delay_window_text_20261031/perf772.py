print('772_HASH_RUNTIME_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base772 import *
out=[]
for w,d,sh,mode in[(2,3,False,'unfenced'),(2,0,False,'unfenced'),(1,0,False,'unfenced'),(1,0,False,'F4')]:
 p=plan(w,d,sh,mode);text=canon(p);t=time.monotonic()
 for i in range(5):digest(p)
 out.append(dict(context=[w,d,sh,mode],canonical_bytes=len(text.encode()),clauses=len(p['clauses']),digest_seconds=(time.monotonic()-t)/5))
save('HASH_RUNTIME_PREFLIGHT.json',dict(contexts=out,measurement_only=True,no_scientific_values_changed=True,own_cpu_seconds=time.process_time()))
print(canon(out),flush=True)
