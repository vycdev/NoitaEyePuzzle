"""Exact reduced trees, restoration mutant, full plant path and nogood controls."""
from sp1198_tree import *
defs(ROOT/'scripts/mf1188_controls.py',{'tiny','brute'},globals())
defs(ROOT/'scripts/nf1192_controls.py',{'crib_for','grade'},globals())
defs(ROOT/'scripts/nf1192_audit.py',{'physical_site','physical'},globals())
def decode(m,ct,key):
 s,h=key.split('|');return physical(m,ct,list(map(int,s.rstrip(',').split(','))),list(map(int,h)))
def expected(m,ct,depth):
 out={}
 for k in brute(m,ct):
  pp=decode(m,ct,k);q=tuple(pp[0][:depth])
  if all(tuple(p[:depth])==q for p in pp):out.setdefault(q,set()).add(k)
 return out
def sets(o):return {tuple(x['prefix']):set(x['keys']) for x in o['survivors']}
def small():
 rows=[];caught=0
 for i in range(12):
  seed=1198103000+i;m=tiny(seed);m['reset']=5;rng=random.Random(seed);sig=list(range(5));rng.shuffle(sig);h=[rng.randrange(2) for _ in range(3)];p=[rng.randrange(3) for _ in range(3)];pt=[p+[rng.randrange(3) for _ in range(n-3)] for n in (9,10,11)];ct=encode(m,pt,sig,h);want=expected(m,ct,3);assert want
  spec=dict(model=m,ct=ct,enumerate=True,depth=3,B=8)
  on=treecall(spec,15,f'repair_small{i}_on');off=treecall(spec|dict(sharing=False),15,f'repair_small{i}_off');assert on['status']==off['status']=='COMPLETE';assert sets(on)==sets(off)==want,(i,sets(on),want)
  mutant=treecall(spec|dict(undo_mutant=True),15,f'repair_small{i}_mutant');caught+=sets(mutant)!=want
  reverse=None
  if i<2:
   reverse=treecall(spec|dict(reverse=True),15,f'repair_small{i}_reverse');assert sets(reverse)==want
  rows.append(dict(case=i,expected_keys=sum(map(len,want.values())),prefixes=len(want),on=on['seal'],off=off['seal'],mutant_disagrees=sets(mutant)!=want,reverse=None if reverse is None else reverse['seal']));write(R/'SMALL_PROGRESS1198.json',dict(rows=rows))
 assert caught>0
 write(R/'SMALL1198.json',dict(status='PASS',puzzles=12,sharing_pairs=12,reversed=2,undo_mutant_caught=caught,rows=rows))
def full():
 pp=read(ROOT/'results/lpfront_1188_20261108/DEV_INPUT_SEAL1188.json')['packets'];rows=[];pool=[]
 for i,p in enumerate(pp[:2]):
  a=read(ROOT/p['packet']['answer']['path']);sig=a['sigma'];h=a['h'];ct=a['ciphertext'];true=a['plaintext'][0][:12]
  # Every prefix is tested incrementally inside a single native process.
  s=treecall(dict(model=a['model'],ct=ct,walk=true,mode=3,depth=12,B=8),45,f'repair_true_path{i}');assert all(x['fixed_point']+x['nogood']+x['bounded_search']==0 for x in s['levels']) and s['completed_depth']==12,s
  r=call(dict(model=a['model'],ct=ct,crib=crib_for(a['plaintext'],'G12'),engine='A'),60,f'repair_true_G12_{i}');g=grade(r,a);assert g['correct']==1027
  o=read(ROOT/r['output']['path']);physical(a['model'],ct,o['sigma'],o['h'],o['plaintext'])
  rng=random.Random(1198104000+i);chunks=[[rng.randrange(27) for _ in range(8)] for _ in range(600)];gen=treecall(dict(model=a['model'],ct=ct,depth=12,B=0,mode=2,words=chunks),240,f'repair_nogood_plant{i}');pool.extend((i,ng) for ng in gen['nogoods']);rows.append(dict(case=i,path=s['seal'],G12=r,grade=g,nogood_generation=profile(gen)))
 assert len(pool)>=200,len(pool)
 rng=random.Random(1198100900);chosen=rng.sample(pool,200);checks=[]
 for z,(i,ng) in enumerate(chosen):
  a=read(ROOT/pp[i]['packet']['answer']['path']);ct=a['ciphertext'];cr=[[-1]*len(r) for r in ct]
  for t,mask in ng:
   assert mask and mask&(mask-1)==0
   for b in range(3):cr[b][t]=mask.bit_length()-1
  r=call(dict(model=a['model'],ct=ct,crib=cr,engine='A'),60,f'reproof{z}')
  if r['status']=='CAPPED':r=call(dict(model=a['model'],ct=ct,crib=cr,engine='A'),300,f'reproof{z}_retry')
  assert r['status']=='UNSAT',(z,ng,r['status'])
  checks.append(dict(case=i,nogood=ng,result=r));
  if z%20==0:write(R/'REPROOFS_PROGRESS1198.json',dict(completed=len(checks),rows=checks))
 write(R/'REPROOFS1198.json',dict(status='PASS',sampled=200,pool=len(pool),rows=checks));write(R/'FULL_CONTROLS1198.json',dict(status='PASS',rows=rows))
def main():
 clock('stage1_start');small();full();write(R/'CONTROLS1198.json',dict(status='PASS',reduced=12,sharing_pairs=12,reverse=2,sampled_nogoods=200,true_paths=2,G12=[1027,1027]));clock('stage1_complete');checkpoint('stage1 persistent trail full keysets restoration mutant 200 independent nogood proofs and true paths')
if __name__=='__main__':main()
