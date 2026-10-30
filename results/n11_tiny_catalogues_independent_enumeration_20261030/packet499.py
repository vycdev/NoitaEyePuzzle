"""Packet-only replay of explicitly pinned step142 synthetic factory."""
import hashlib, importlib.util, json, random
from pathlib import Path
root=Path(__file__).resolve().parent
p=root/'generated/deps/model.py'
assert hashlib.sha256(p.read_bytes()).hexdigest()=='f5aea27a1ededc0a6dd5ddb7ee131ef086c6429977fe18135997eb01fd47e4c5'
spec=importlib.util.spec_from_file_location('factory499',p); factory=importlib.util.module_from_spec(spec);spec.loader.exec_module(factory)
for i in range(12):
    tag=463000000+i; params=factory.params(6 if i<10 else 7); params['f']=max(params['a'],params['f'])
    params.update(lengths=[11]*9,a=3,m=1,motif_min=2,motif_max=2,motif_offsets=[2,3])
    packet,_=factory.plant(params,tag)
    ct=packet['ciphertext']
    if i in (8,9):
        r=random.Random(tag); ct=[row[:7]+[] for row in ct]
        for row in ct:
            for _ in range(4):
                x=r.randrange(params['n']-1);row.append(x+(x>=row[-1]))
    out={'tag':tag,'params':params,'ciphertext':ct}
    (root/'generated'/f'packet{tag}.json').write_text(json.dumps(out,sort_keys=True,separators=(',',':'))+'\n')
    (root/'generated'/f'packet{tag}.txt').write_text(' '.join(map(str,[params['n']]+sum(ct,[])))+'\n')
