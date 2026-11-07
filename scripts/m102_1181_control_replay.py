"""Retain and independently replay the deterministic supplied-key controls."""
from m102_1181_models import *
from m102_1181_decode import decode
from m102_1181_physical import physical
rows=[]
for name in DESIGNS:
 seed=1181200000+DESIGNS.index(name);r=random.Random(seed);pt=[[r.randrange(27) for _ in range(n)] for n in L];key=key_draw(name,seed);ct=encode(name,key,pt);spec=dict(name=name,ct=ct,supplied=key);out=decode(**spec);assert out['plaintext']==pt and physical(name,out['key'],out['plaintext'])==ct
 write(G/f'inputs/control_{name}.json',spec);write(G/f'outputs/control_{name}.json',out);rows.append(dict(name=name,seed=seed,correct=1027,independent_reencryption=True))
write(R/'CONTROL_REPLAY1181.json',dict(status='PASS',rows=rows,scope='Exact seed replay of earlier exposed controls, not fresh recovery or gate credit.'))
