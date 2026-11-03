"""Independent source/provenance recount, with no puzzle search import."""
from m68c982_common import *
from m68c982_verify import reencrypt,cross972

def main():
 boundary('4 independent source audit begin');t0=time.monotonic();records=[];fresh=load(OUT/'FRESHNESS982.json');order=load(OUT/'FREEZE982.json')['order'];tree=[(i,j,24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in(4,6,7,8)and j in(4,6,7,8)else 5)for i in range(9)for j in range(i+1,9)];groups=[([0,1,2],[28,31,34]),([0,1,2],[64,67,70]),([3,4,5,6,7],[28,31,34,37,40]),([3,8],[65,73]),([5,8],[78,39])]
 parent=list(range(1027))
 def root(x):
  while parent[x]!=x:x=parent[x]
  return x
 def join(a,b):parent[root(b)]=root(a)
 for b,c,n in tree:
  for k in range(n):join(OFF[b]+k,OFF[c]+k)
 pairs=[]
 for bodies,starts in groups:
  for i in range(len(bodies)):
   for j in range(i+1,len(bodies)):
    b,c,s,u=bodies[i],bodies[j],starts[i],starts[j];pairs.append((b,s,c,u,34))
    for k in range(-6,34):join(OFF[b]+s+k,OFF[c]+u+k)
 ids=[root(k)for k in range(1027)];adj={}
 for b,c,n in tree:
  a,z=ids[OFF[b]+n],ids[OFF[c]+n];assert a!=z;adj.setdefault(a,set()).add(z);adj.setdefault(z,set()).add(a)
 for j,cell in enumerate(order):
  A,R,shape=cell['A'],cell['rule'],cell['S_star'];name=f'{R}_A{A}';gate=OUT/(name+'_GATE982.json')
  if not gate.exists():continue # Do not reveal an unsealed incomplete cohort.
  assert(GEN/'seals'/(name+'_gate.json')).exists()
  item=load(ROOT/'results/marathon68_980_20261103/MENU_INDEX980.json')[f'A{A}_real'];entries=[json.loads(s)for s in(ROOT/item['path']).read_text().splitlines()]
  for i,book in enumerate(fresh['chosen'][str(A)]):
   an=load(GEN/'answers'/(name+f'_p{i}.json'));packet=load(GEN/'packets'/(name+f'_p{i}.json'));seed=982000000+10000*j+100*i;rng=random.Random(seed);hidden=rng.randrange(2000);assert hidden==an['hidden']and seed==an['seed']and book['book']==an['book']
   sourcepath=ROOT/book['normalized'][str(A)]['path'];assert sha(sourcepath)==book['normalized'][str(A)]['sha256'];source=[alphabet(A).index(c)for c in sourcepath.read_text()];values={}
   for b,(row,n)in enumerate(zip(entries[hidden]['prefixes'],SHAPES[shape])):
    for k,c in enumerate(row[:n]):
     ident=ids[OFF[b]+k];v=alphabet(A).index(c);assert values.get(ident,v)==v;values[ident]=v
   r=random.Random(seed+1);source_positions=[]
   for b,n in enumerate(L):
    off=r.randrange(max(1,len(source)-n));assert off==an['windows'][b]['source_offset']
    for k in range(n):
     ident=ids[OFF[b]+k]
     if ident in values:continue
     at=off+k;forbidden={values[v]for v in adj.get(ident,[])if v in values}
     while source[at%len(source)]in forbidden:at+=1
     values[ident]=source[at%len(source)];source_positions.append((ident,at%len(source)))
   text=[[values[ids[OFF[b]+k]]for k in range(n)]for b,n in enumerate(L)];assert text==an['text'];assert an['w']==[rng.choice(d)for d in domains(A,R)];q=list(range(83));rng.shuffle(q);assert q==an['q'];ct=packet['ciphertext'];assert reencrypt(text,an['w'],q,A,R)==ct;framing(ct)
   for b,s,c,u,n in pairs:assert text[b][s-6:s+n]==text[c][u-6:u+n]and pattern(ct[b][s-3:s+n])==pattern(ct[c][u-3:u+n])
   last_verified=(A,R,an,ct)
   records.append(dict(plant=name+f'_p{i}',book=book['book'],hidden_entry=entries[hidden]['id'],source_components=len(source_positions),passages=18,forks=36,full_key_characters=1027,status='PASS'))
 A,R,an,ct=last_verified;assert reencrypt(an['text'],an['w'],an['q'],A,R)==ct;cross972(ct,dict(text=an['text'],w=an['w'],q=an['q']),A,R)
 badq=an['q'][:];u,v=sorted(set(flatten(ct)))[:2];badq[u],badq[v]=badq[v],badq[u];assert reencrypt(an['text'],an['w'],badq,A,R)!=ct
 try:cross972(ct,dict(text=an['text'],w=an['w'],q=badq),A,R)
 except AssertionError:fault_caught=True
 else:raise AssertionError('Injected synthetic naming fault escaped972 verifier')
 charge('independent_source_recount',time.monotonic()-t0);save(OUT/'SOURCE_RECOUNT982.json',dict(status='PASS',plants=records,fault_model=dict(A=A,rule=R),fault_positive_control=True,injected_naming_fault_caught=fault_caught,search_imported=False,scope='Fresh sources, hidden-menu seed and full-key replay; only fully sealed cells.'));boundary('4 independent source audit pass checkpoint')
if __name__=='__main__':main()
