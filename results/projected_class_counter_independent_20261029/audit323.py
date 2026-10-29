import json, hashlib, itertools, math
from pathlib import Path
import counter323 as c
R=Path(__file__).resolve().parent;G=R/'generated'
def physical(p,k,mode):
 n=p['n'];a=p['a'];reads=[2*i for i in range(a)];fallback=next(x for x in range(n) if x not in reads)
 assert sorted(k['deck'])==list(range(n)) and all(tuple(t) in c.bank(n,a,i) for i,t in enumerate(k['actions']))
 for word,ct in zip(p['words'],p['cipher']):
  d=k['deck'][:]; hist=[];previous=None
  for x,card in zip(word,ct):
   sites=[reads[y if mode=='K0' else (sum(hist)-y)%a] for y in range(a)]
   actual=[fallback if previous is not None and d[s]==previous else s for s in sites]
   assert d[actual[x]]==card
   candidates=[y for y,s in enumerate(actual) if d[s]==card];assert candidates==[x]
   previous=card;t=k['actions'][x];d=[d[(t[pos]+1)%n] for pos in range(n)];hist=(hist+[x])[-3:]
 return True
def run():
 c.checkpoint('before independent audit'); summaries={}; count=0
 for stage in ('REHEARSAL','PILOT','MAIN'):
  path=R/(stage+'_SEAL.json')
  if not path.exists():continue
  rows=json.loads(path.read_text());assert len({(x['seed'],x['mode']) for x in rows})==len(rows)
  for row in rows:
   p=json.loads((G/row['packet']).read_text());res=json.loads((G/row['output']).read_text());base,key=c.plant(p['n'],p['a'],row['seed']);assert base=={k:p[k] for k in ('n','a','words')} and c.encode(base,key,row['mode'])==p['cipher'];assert c.digest(G/row['output'])==row['sha256'];c.final(p,row['mode'],res)
   for witness in res['witnesses']:physical(p,witness,row['mode']);count+=1
  summaries[stage]=len(rows)
 c.dump(R/'AUDIT.json',{'rows':summaries,'witnesses':count,'physical_and_decode':'pass','seed_regeneration':'pass','unique_rows_and_seal_hashes':'pass'});c.checkpoint('independent audit complete')
if __name__=='__main__':run()
