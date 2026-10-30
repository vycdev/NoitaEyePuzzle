import json,copy,hashlib
from pathlib import Path
from instrument import packet
O=Path(__file__).resolve().parent
p=json.loads((O/'generated/pilot_a/packets.jsonl').read_text().splitlines()[0]);packet(p)
q=copy.deepcopy(p);k=q['key'];N=len(k['deck'])
for a,pairs in enumerate(k['core_pairs']):
 t=list(range(N))
 for x,y in reversed(pairs):t[x],t[y]=t[y],t[x]
 k['actions'][a]=[k['S'][x] for x in t]
assert k['actions']!=p['key']['actions']
blob=json.dumps(q,sort_keys=True).encode();digest=hashlib.sha256(blob).hexdigest()
try:packet(q)
except AssertionError: status='rejected'
else: status='ACCEPTED'
assert status=='rejected'
print(json.dumps({'post_pilot_only':True,'reversed_swap_order':'rejected','rehash':digest,'gate_credit':False},sort_keys=True))
