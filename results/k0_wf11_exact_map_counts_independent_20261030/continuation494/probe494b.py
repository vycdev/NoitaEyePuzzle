#!/Users/vycdev/eyeloop/venv/bin/python
import json,random,importlib.util,pathlib
p=pathlib.Path(__file__).resolve().parent
sp=importlib.util.spec_from_file_location('audit494b',p/'audit494b.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
out={'small':{},'N83':{}}
for n in range(4,13):
 r,u=m.wf(n); bad=[(a,b) for a in range(3) for b in range(3) if r[b]<n and u[a][r[b]]==r[a]];legal=max(r)<n and not bad
 words=[]
 if legal:
  for seed in range(32):
   rng=random.Random(494200000+n*100+seed);w=[rng.randrange(3) for _ in range(60)];c=m.codec(r,u,w)
   assert m.codec(r,u,c,True)==w and all(a!=b for a,b in zip(c,c[1:]));words.append([w,c])
 out['small'][str(n)]={'readers':r,'violations':bad,'legal':legal,'words':words}
for A in (26,29):
 r,u=m.wf(83,A);assert all(u[a][r[b]]!=r[a] for a in range(A) for b in range(A))
 affine=[]
 for alpha in range(1,83):
  for beta in range(83):
   d=[(alpha*x+beta)%83 for x in range(83)]
   affine.append([alpha,beta,m.codec(r,u,[0],deck=d)[0],m.codec(r,u,[1],deck=d)[0]])
 assert len({tuple(x[2:]) for x in affine})==6806
 choices=[]
 for a in range(3,A):
  t=[(x-1)%83 for x in u[a]];inv=[0]*83
  for i,v in enumerate(t):inv[v]=i
  v=tuple((x+1)%83 for x in inv);assert v!=u[a] and all(v[r[b]]!=r[a] for b in range(A))
  alt=list(u);alt[a]=v;word=[a]+[0]*83;base=m.codec(r,u,word);other=m.codec(r,alt,word);assert base!=other
  choices.append({'a':a,'generator_action':u[a],'inverse_action':v,'word':word,'generator_output':base,'inverse_output':other})
 out['N83'][str(A)]={'affine':affine,'selectors':choices}
print(json.dumps(out,sort_keys=True,separators=(',',':')))
