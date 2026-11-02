"""Deterministic replay of the recorded number of timed search chunks.
This regenerates archived choices; it is not a new anatomy attempt.
"""
from common881 import *
import plans881 as P
CELLS=['BIN_F','RUN_F','PAIR_F','SUM_F']
def pack():
 out=dict(chunk_iterations=18000,pilot={},main={},fixed={})
 refined={(x['cell'],x['index'])for x in read(D/'B_PLANS.json')['refinement']}
 for bank,folder,n,base in [('pilot','plans',128,881410000),('main','mainplans',512,881420000)]:
  for c in CELLS:
   records=[]
   for i in range(n):
    p=read(G/folder/f'{c}_{i}.json');a=p['anatomy'];r=len(a.get('search_round_doses',[None]));records.append([r if bank=='main'else r if(c,i)in refined else 0,'search_round_doses'in a,digest(p)])
   out[bank][c]=dict(base=base,records=records)
 for c in ['REAL','NONE']:out['fixed'][c]=digest(read(G/'plans'/f'{c}_0.json'))
 write(D/'PLAN_REPLAY.json',out)
def chunks(c,trial,n,initial=None):
 P.setup();fn=P.SEARCH.optimize881;monotonic=time.monotonic;calls=0
 def step(*args):
  nonlocal calls
  result=fn(*args);calls+=1;return result
 try:
  P.SEARCH.optimize881=step;time.monotonic=lambda:5.0 if calls>=n else 0.0
  result=P.build(c,trial,initial=initial)
 finally:P.SEARCH.optimize881=fn;time.monotonic=monotonic
 assert calls==n,(c,trial,calls,n)
 return result

def replay(bank,c,i,spec):
 rounds,had,expected=spec[bank][c]['records'][i];trial=spec[bank][c]['base']+i
 if bank=='pilot':
  p=chunks(c,trial,1)
  if rounds:p=chunks(c,trial,rounds,p)
  if not had:p['anatomy'].pop('search_round_doses',None)
 else:p=chunks(c,trial,rounds)
 assert digest(p)==expected,(bank,c,i,digest(p),expected)
 return p

def check():
 clock('plan_replay_before');tic=time.monotonic();spec=read(D/'PLAN_REPLAY.json');checked=[]
 for bank in ['pilot','main']:
  for c in CELLS:
   indices=set(range(16))
   if bank=='pilot':indices.update(i for i,r in enumerate(spec[bank][c]['records'])if r[0])
   for i in sorted(indices):replay(bank,c,i,spec);checked.append([bank,c,i])
 for c,h in spec['fixed'].items():assert digest(P.build(c,0))==h
 write(D/'PLAN_REPLAY_VALIDATION.json',dict(passed=True,plans=len(checked),checked=checked,seconds=time.monotonic()-tic,explanation='Literal chunk counts remove wall-clock dependence. Physical plans and all metadata hashes agree, including every pilot refinement and16 main plans per intervention.'))
 checkpoint('plan_replay_complete',plans=len(checked),seconds=time.monotonic()-tic)
def restore():
 spec=read(D/'PLAN_REPLAY.json');assert not(G/'plans').exists()and not(G/'mainplans').exists(),'Preserve existing plan banks before restoration'
 for bank,folder in [('pilot','plans'),('main','mainplans')]:
  path=G/folder;path.mkdir()
  for c in CELLS:
   for i in range(len(spec[bank][c]['records'])):write(path/f'{c}_{i}.json',replay(bank,c,i,spec))
 for c,h in spec['fixed'].items():
  p=P.build(c,0);assert digest(p)==h
  for i in range(128):write(G/'plans'/f'{c}_{i}.json',p)
if __name__=='__main__':pack()if sys.argv[1]=='pack'else restore()if sys.argv[1]=='restore'else check()
