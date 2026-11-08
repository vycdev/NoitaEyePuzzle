"""Four invented framed packets exercise structural parent preservation."""
from bp1206_common import *
from bp1206_null import parent_null
rows=[]
for i in range(4):
 rng=random.Random(1206103000+i);parent=[[rng.randrange(83)for _ in range(n)]for n in L]
 # A forced isomorph core uses independent glyph permutations in three bodies.
 core=[rng.randrange(20)for _ in range(34)]
 for b,st in [(0,54),(1,57),(2,60)]:
  glyphs=rng.sample(range(83),20);parent[b][st:st+34]=[glyphs[a]for a in core]
 a=parent_null(parent,1206103200+i);b=parent_null(parent,1206103200+i);assert a==b and a['status']=='PASS'
 assert all(x[:49]==y[:49]and collections.Counter(x)==collections.Counter(y)for x,y in zip(parent,a['ciphertext']))
 write(G/f'outputs/parent_control_{i}.json',dict(parent=parent,output=a));rows.append(dict(case=i,status='PASS',seed_replayed=True,certificate=a['certificate'],bulk=pin(G/f'outputs/parent_control_{i}.json')))
dump('PARENT_CONTROLS1206',dict(status='PASS',cases=4,rows=rows,Eye_imports=0,law='1196 structural block shuffle with all9 first49 spans locked'))
print('PARENT CONTROLS PASS 4/4;0Eyeimports',flush=True)
