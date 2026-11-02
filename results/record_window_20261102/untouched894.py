"""Same frozen source/encoder/counter run, equivalent native inverse checks."""
from run894 import *
from fast894 import fast_i,fast_k
import runtime894 as R
verify_freeze();e=read(D/'INVERSE_EQUIVALENCE.json');assert e['passed']
for name,h in e['pins'].items():assert sha(D/name)==h
assert sha(G/'inverse_fast894.dylib')==e['native_sha']
clock('untouched_inverse_adapter_before')
write(D/'UNTOUCHED_ADAPTER_FREEZE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),code_sha=sha(D/'untouched894.py'),inverse_equivalence=sha(D/'INVERSE_EQUIVALENCE.json'),original_freeze=sha(D/'FREEZE.json'),change='Native exact inverse checks replace Python inverse checks only; every message still round-trips. Encoder/counter/source/key/seeds/n/selection/floors/labels unchanged. Independent recount uses original Python inverse.'))
R.decodeI=fast_i;R.decodeK=fast_k
cells={}
for c,st in read(D/'SELECTION.json')['selected'].items():cells.setdefault(st,[]).append(c.rsplit('__',1)[1])
run('untouched',cells,1024,untouched=True)
