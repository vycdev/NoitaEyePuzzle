from kb1185_common import *
COPIES=[(i,54+3*i,j,54+3*j,34) for i,j in itertools.combinations(range(3),2)]+[(i,50+2*(i-3),j,50+2*(j-3),34) for i,j in itertools.combinations(range(3,9),2)]
defs(ROOT/'scripts/rt1065_controls.py',{'opening','plaintext'},globals())
def structural(ct):
 return dict(lengths=list(map(len,ct)),forks=sum(lcp(ct[i],ct[j])==k for i,j,k in TREE),mask49=[a==b for a,b in zip(ct[0][:49],ct[1][:49])]==([True]*24+[False]*4+[True]*4+[False]*4+[True]*13),labels=len(set(sum(ct,[]))),doubles=sum(a==b for r in ct for a,b in zip(r,r[1:])))
def base_source(seed,corpus):return plaintext(seed,corpus),COPIES
defs(ROOT/'scripts/pd1086_source.py',{'source_join'},globals())
def plant(name,seed,book,tag):
 m=recipe(name,3);rng=random.Random(seed);h=[rng.randrange(3) for _ in range(27)];naming=list(range(83));random.Random(seed+3000).shuffle(naming)
 pt,prov=plaintext(seed,(ROOT/book['normalized']['path']).read_text());copies=COPIES;ct=literal_encode(m,pt,naming,h);assert encode(m,pt,naming,h)==ct
 ap=G/f'answers/{tag}.json';ip=G/f'inputs/{tag}.json';write(ap,dict(seed=seed,book=book['book'],model=m,h=h,naming=naming,plaintext=pt,provenance=prov,ciphertext=ct));write(ip,dict(ciphertext=ct))
 return dict(host=name,seed=seed,book=book['book'],answer=pin(ap),input=pin(ip),structural=structural(ct))
# Nulls for recovery pilots: iid glyphs, reset opening-tree conditioned only.
# Owner-gate and Eye-parent kernels are frozen separately before those inputs.
def random_packet(seed,opening_parent=None):
 rng=random.Random(seed);ct=[[rng.randrange(83) for _ in range(n)] for n in L]
 if opening_parent:
  for b in range(9):ct[b][:49]=opening_parent[b][:49]
 return ct
if __name__=='__main__':
 books=[b for b in read(R/'SOURCES1185.json')['books'] if b['role']=='plant'];rows=[]
 for i,name in enumerate(('TOPDECK','BANK1')):
  for j in range(2):rows.append(plant(name,1185100000+2*i+j,books[j],f'dev_{name}_{j}'))
 write(R/'DEV_INPUT_SEAL1185.json',dict(exposed=True,rows=rows))
