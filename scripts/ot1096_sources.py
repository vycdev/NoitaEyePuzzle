"""Fresh public prose sources; no Eye inputs."""
from ot1096_source import *
defs(ROOT/'scripts/ct1085_sources.py',{'fetch'},globals())

def sources(slot,label):
 path=R/f'SOURCE_{label}1089.json'
 if path.exists():return read(path)['books']
 res=read(R/'RESERVATIONS1089.json');old=set(read(G/'foreign_union1089.json')['hashes']);selected=[];rejected=[]
 for bid in res['reserved_ids'][slot*60:(slot+1)*60]:
  try:
   row=fetch(bid)
   assert not{row['raw']['sha256'],row['normalized']['sha256'],row['collapsed_sha256'],row['normalized_newline_sha256']}&old,'Prior source collision'
   selected.append(row);print('SOURCE',label,bid,row['title'].replace('\n',' '),flush=True)
  except Exception as e:rejected.append(dict(book=bid,error=repr(e)));print('SOURCE_SKIP',bid,str(e),flush=True)
  write(path,dict(before_cohort_plants=True,books=selected,used_ids=[b['book']for b in selected],rejected=rejected,slot=slot))
  if len(selected)==4:break
 assert len(selected)==4,'Frozen60source candidates exhausted'
 res['used_ids']=sorted(set(res['used_ids'])|{b['book']for b in selected});write(R/'RESERVATIONS1089.json',res)
 return selected

SHAPES=[[24,24,24,5,9,5,20,20,20],[2,2,2,5,9,5,9,9,9],[2]*9]
ADMITTED=['TOPDECK','PORT7','PORT10','BANK1','BANK2','H27']
def crib_of(pt,shape):return [r[:n]for r,n in zip(pt,shape)]
def plant(name,seed,book,path):
 m=recipe(name);h=classes(m,seed);sigma=list(range(83));random.Random(seed+3000).shuffle(sigma)
 pt,provenance,copies=source_join(m,seed,(ROOT/book['normalized']['path']).read_text(),h)
 ct=encode(m,pt,sigma,h)
 write(path,dict(recipe=m,seed=seed,book=book['book'],ciphertext=ct,plaintext=pt,naming=sigma,classmap=h,provenance=provenance,copies=copies))
 return read(path)

def wrong_crib(pt,shape,seed):
 # One uniform alphabet permutation preserves the opening tree and exact lengths.
 rng=random.Random(seed);p=list(range(27));rng.shuffle(p)
 out=[[p[a]for a in row]for row in crib_of(pt,shape)]
 assert out!=crib_of(pt,shape)
 return out
