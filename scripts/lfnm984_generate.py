"""Menu-crib puzzle plants, with fresh public prose at every other free site."""
from lfnm984_common import *
from lfnm984_model import encode
from lfnm984_physical import replay
from lfnm984_nulls import null904
PAIRS=[(b,s,bs[j],ss[j],34)for bs,ss in GROUPS for i,(b,s)in enumerate(zip(bs,ss))for j in range(i+1,len(bs))]
def make(book,entry,shape,seed):
 parent=list(range(1027))
 def root(x):
  while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
  return x
 def join(x,y):parent[root(y)]=root(x)
 for b,c,n in TREE:
  for j in range(n):join(OFF[b]+j,OFF[c]+j)
 for b,s,c,t,n in PAIRS:
  for j in range(n):join(OFF[b]+s+j,OFF[c]+t+j)
 ids=[root(x)for x in range(1027)];values={};origins={};edges=set()
 for b,c,n in TREE:
  x,y=ids[OFF[b]+n],ids[OFF[c]+n];assert x!=y;edges.add(tuple(sorted((x,y))))
 for b,row in enumerate(crib(entry,shape)):
  for j,a in enumerate(row):
   x=ids[OFF[b]+j];assert x not in values or values[x]==a,('menu copy conflict',b,j);values[x]=a;origins[x]=dict(kind='menu',body=b,position=j)
 for x,y in edges:
  if x in values and y in values:assert values[x]!=values[y],'menu fork conflict'
 text=(G/'books'/f'A27_{book}.txt').read_text();rng=random.Random(seed);windows=[]
 for b in range(9):
  off=rng.randrange(len(text)-L[b]);windows.append(off)
  for j in range(L[b]):
   x=ids[OFF[b]+j]
   if x in values:continue
   forbidden={values[y if x==z else z]for z,y in edges if x in(z,y)and(y if x==z else z)in values}
   pos=off+j
   while ABC.index(text[pos%len(text)])in forbidden:pos+=1
   values[x]=ABC.index(text[pos%len(text)]);origins[x]=dict(kind='book',offset=pos%len(text))
 pt=[[values[ids[OFF[b]+j]]for j in range(L[b])]for b in range(9)];validate_framing(pt)
 assert len(PAIRS)==18 and all(pt[b][s:s+n]==pt[c][t:t+n]for b,s,c,t,n in PAIRS)
 keyrng=random.Random(seed+1000);w=[keyrng.randrange(27)for _ in range(4)];q=list(range(83));keyrng.shuffle(q)
 ct=encode(w,q,pt);validate_framing(ct);assert all(x!=y for b in ct for x,y in zip(b,b[1:]));replay(w,q,pt,ct)
 return dict(book=book,seed=seed,entry=entry['id'],text=pt,w=w,q=q,pairs=PAIRS,ids=ids,origins=origins,windows=windows,passages=18,forks=36),ct
def main():
 clock('stage3_generation_before');check_new(gate=True);t=time.monotonic();f=read(R/'FREEZE984.json')
 assert(R/'FREEZE_PUSHED984.json').exists();m=menus()['A27_real'];books=read(R/'FRESHNESS984.json')['chosen'];records=[];certs=[]
 for i,book in enumerate(books):
  check_new(gate=True);hidden=random.Random(984100000+i).randrange(2000)
  ans,ct=make(book['book'],m[hidden],f['shape'],984110000+i);ans['hidden_index']=hidden
  indices=list(range(2000))if f['menu_size']==2000 else sorted(random.Random(984120000+i).sample([x for x in range(2000)if x!=hidden],499)+[hidden])
  write(G/'answers'/f'gate_{i}.json',ans);write(G/'inputs'/f'gate_{i}.json',dict(ciphertext=ct,menu_indices=indices))
  records.append(dict(plant=i,book=book['book'],passage_checks=18,fork_checks=36,input_sha256=sha(G/'inputs'/f'gate_{i}.json'),answer_sha256=sha(G/'answers'/f'gate_{i}.json')))
  for j in range(2):
   nul,cert=null904(ct,984200000+4*i+j,PAIRS);assert nul is not None,cert;cert.update(plant=i,null=j);certs.append(cert)
   sample=sorted(random.Random(984210000+4*i+j).sample([x for x in range(2000)if x!=hidden],250)+[hidden])
   write(G/'inputs'/f'gate_null_{i}_{j}.json',dict(ciphertext=nul,menu_indices=sample))
 write(R/'GATE_INPUT_SEAL984.json',dict(records=records,nulls={p.name:sha(p)for p in(G/'inputs').glob('gate_null_*.json')},before_solver=True,answers_not_graded=True));write(R/'GATE_NULL_CERTIFICATES984.json',certs)
 charge('gate_generation_and_null_certification',time.monotonic()-t);clock('stage3_generation_checkpoint')
if __name__=='__main__':main()
