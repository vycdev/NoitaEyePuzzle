from laws877 import *
from decoder877 import decode
CELLS=[f'{i:03b}'for i in range(8)]
def run():
 checkpoint('law_before');tic=time.monotonic()
 bases=keybatch([dict(trial=877010000+i,index=i,A=27 if i%2==0 else 30,check=i<2)for i in range(256)],G/'law_bases')
 checks=[]
 for b in bases[:2]:
  for cell in ['000','111']:
   k=build(frame(b,cell,b['trial']),b['seed'],cell)
   old=b['old'+cell];assert k['actions']==old['actions']and k['tapes']==old['tapes']and k['core_attempts']==old['core_attempts'],('compiled differs',cell)
  zero=copy.deepcopy(b['old111']);zero.update(d=0,naming=1);c,g,s=encode(zero,b['delay0']['seq']);fixed=copy.deepcopy(zero);fixed['naming']=0
  assert c==b['delay0']['out']==encode(fixed,b['delay0']['seq'])[0]and b['delay0']['back']==b['delay0']['seq']and b['delay0']['final_queue']==[]
  checks.append(dict(A=b['A'],characters=len(c),equal_fixed=True,empty_queue=True,real_870_codec=True))
 write(D/'DELAY0.json',checks)
 routes={};caps={};allkeys={};summaries={}
 for cell in CELLS:
  checkpoint('law_cell_before_'+cell)
  raw=[build(frame(b,cell,b['trial']),b['seed'],cell,'W')for b in bases[:128]]
  nc=sum(bool(k.get('not_built'))for k in raw);route='G'if cell[-1]=='1'and nc/128>.05 else'W';routes[cell]=route if cell[-1]=='1'else'K0';caps[cell]=dict(n=128,caps=nc,rate=nc/128,selected_route=routes[cell])
  keys=raw+[build(frame(b,cell,b['trial']),b['seed'],cell,'W')for b in bases[128:]]if route=='W'else[build(frame(b,cell,b['trial']),b['seed'],cell,'G')for b in bases]
  allkeys[cell]=keys;records=[]
  for i,(b,k)in enumerate(zip(bases,keys)):
   if k.get('not_built'):records.append(dict(A=b['A'],not_built=True,reason=k['reason']));continue
   audit(k);rng=random.Random(877300000+b['trial']);chars=guards=selected=0
   for n in L:
    body=[rng.randrange(b['A'])for _ in range(n)];c,g,s=encode(k,body);back,dg,ds=decode(c,k);assert back==body and(g,s)==(dg,ds)and all(x!=y for x,y in zip(c,c[1:]));chars+=n;guards+=g;selected+=s
   records.append(dict(A=b['A'],not_built=False,chars=chars,guards=guards,selected=selected,proposals=sum(k['core_attempts']),accepted=b['A'],WF=len(k['dial']['WF']),WN=len(k['dial']['WN']),bank_price=k['bank_price_fixed_S']))
  summaries[cell]=dict(route=routes[cell],route_pilot=caps[cell],by_alphabet={str(A):dict(keys=sum(r['A']==A for r in records),built=sum(r['A']==A and not r['not_built']for r in records),characters=sum(r.get('chars',0)for r in records if r['A']==A),guards=sum(r.get('guards',0)for r in records if r['A']==A),selected_guards=sum(r.get('selected',0)for r in records if r['A']==A),accepted=sum(r.get('accepted',0)for r in records if r['A']==A),proposals=sum(r.get('proposals',0)for r in records if r['A']==A))for A in [27,30]})
  write(G/('law_'+cell+'.json'),records);write(D/'ROUTES.json',routes);write(D/'LAW.json',summaries);checkpoint('law_cell_complete_'+cell,summary=summaries[cell],stage_s=time.monotonic()-tic)
  assert time.monotonic()-tic<2400,'law stage limit'
 with(G/'law_keys.jsonl').open('w')as f:
  for cell,keys in allkeys.items():
   for b,k in zip(bases,keys):f.write(canon(dict(cell=cell,trial=b['trial'],A=b['A'],key=k))+'\n')
 # Tiny finite enumeration validates the exact conditioned-bank sampler/count.
 tiny=[]
 for S in [[0,2,1,4,3],[1,2,3,4,0],[1,0,3,4,2]]:
  for A in range(1,4):
   exact=sum(not any(S[p]in q for p in q)for q in itertools.combinations(range(len(S)),A));dp=Bank(S,A);assert exact==dp.total;tiny.append(dict(S=S,A=A,count=exact))
 write(D/'BANK_DP_CHECK.json',tiny);write(D/'PRICES.json',prices());checkpoint('law_complete',seconds=time.monotonic()-tic,all_built=all(g['built']==128 for z in summaries.values()for g in z['by_alphabet'].values()))
if __name__=='__main__':run()
