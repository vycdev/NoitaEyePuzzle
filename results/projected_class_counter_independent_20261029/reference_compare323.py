import json,time,signal,itertools
from pathlib import Path
from pysat.solvers import Cadical195
import counter323 as c
from audit323 import physical
import reference_builder323 as ref
R=Path(__file__).resolve().parent;G=R/'generated'
def run(p,mode,cap=2001):
 q={**p,'reads':[2*i for i in range(p['a'])],'mode':mode};built=ref.build(q);s=Cadical195(bootstrap_with=built['clauses']);pool=built['pool'];initial=built['initial'];options=built['actions'];obs=sorted(set(itertools.chain.from_iterable(p['cipher'])));out=[];status='CAP';start=time.monotonic()
 try:
  while len(out)<cap:
   try:signal.setitimer(signal.ITIMER_REAL,30);sat=s.solve();signal.setitimer(signal.ITIMER_REAL,0)
   except c.Alarm:status='TIMEOUT';break
   if not sat:status='EXHAUSTED';break
   model=set(v for v in s.get_model() if v>0);pos=[next(x for x in range(p['n']) if initial[card][x] in model) for card in range(p['n'])];ix=[next(j for j in range(len(opts)) if pool.id(('a',a,j)) in model) for a,opts in enumerate(options)];key={'deck':[pos.index(x) for x in range(p['n'])],'actions':[options[a][j] for a,j in enumerate(ix)]};physical(p,key,mode);out.append(c.sig(p,key));s.add_clause([-initial[card][pos[card]] for card in obs]+[-pool.id(('a',a,j)) for a,j in enumerate(ix)])
 finally:signal.setitimer(signal.ITIMER_REAL,0);s.delete()
 return {'status':status,'classes':len(out),'sha256':c.hashed_set(out),'seconds':time.monotonic()-start}
c.checkpoint('before reference comparison');tiny=json.loads((R/'TINY.json').read_text());found=[]
for row in tiny:
 p={'n':row['n'],'a':2,'words':None,'cipher':row['cipher']};name=row['name']
 if name.startswith('fixture'):
  n=row['n'];variant=int(name[-1]);import random
  rng=random.Random(318010000+10*n+variant);rng.sample(range(n),n)
  for a in range(2):rng.choice(c.bank(n,2,a))
  p['words']=([[0]] if variant==0 else [[0],[1]]) if n==4 else [[rng.randrange(2) for _ in range(18)],[rng.randrange(2) for _ in range(14)]]
 else:p['words']=[[[0]],[[0],[1]],[[0,1,0]],[[1,1,1],[1,1]]][int(name[-1])]
 result=run(p,row['mode']);assert result['status']=='EXHAUSTED' and result['classes']==row['classes'] and result['sha256']==row['sha256'],(row,result);found.append(result)
c.checkpoint('reference tiny complete'); main=[]
for row in json.loads((R/'MAIN_SEAL.json').read_text()):
 p=json.loads((G/row['packet']).read_text());r=run(p,row['mode'],16);own=json.loads((G/row['output']).read_text());assert r['status']!='EXHAUSTED' or (own['status']=='EXHAUSTED' and r['classes']==own['lower_bound'] and r['sha256']==c.hashed_set([c.sig(p,k) for k in own['witnesses']]));main.append({'seed':row['seed'],'mode':row['mode'],**r});c.checkpoint('reference '+str(row['seed'])+' '+row['mode'])
c.dump(R/'REFERENCE.json',{'tiny_fibres':len(found),'tiny_mismatches':0,'main':main,'predecessor_cnf_sha256':c.digest(R/'reference_builder323.py')})
