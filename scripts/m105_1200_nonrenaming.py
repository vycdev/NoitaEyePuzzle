"""Actual reduced-puzzle key-set comparison, without Eye inputs."""
from m105_1200_models import *
def reduced(cfg):
 active=[0,1,26];bodies=[[0,1,26,0,26,1,0,1],[26,1,0,26,0,1,26,0]]
 models=[('candidate',cfg),('M1-3',cfg|dict(groups=list(range(27)),group_count=27,steps=[0,1,2],r=3,reset_interval=0,reset49=False)),('M1-6',cfg|dict(groups=list(range(27)),group_count=27,steps=list(range(6)),r=6,reset_interval=0,reset49=False))]
 def keys(m):
  groups=sorted(set(m['groups'][a]for a in active))
  for values in itertools.product(range(m['r']),repeat=len(groups)):
   values=dict(zip(groups,values));yield [values.get(g,0)for g in m['groups']]
 def table(m,tau,prev,t):return rankperm((t+(0 if inactive(m,t)else m['steps'][tau[prev]]))%13)
 def encode_toy(m,tau):return [[table(m,tau,row[t-1]if t else 0,t)[a+1]for t,a in enumerate(row)]for row in bodies]
 def decode_toy(m,tau,ct):
  pt=[]
  for row in ct:
   rr=[]
   for t,g in enumerate(row):
    tab=table(m,tau,rr[-1]if t else 0,t);aa=[a for a in active if tab[a+1]==g]
    if not aa:return None
    assert len(aa)==1;rr.append(aa[0])
   pt.append(rr)
  return pt
 witness=None
 for tau in keys(cfg):
  ct=encode_toy(cfg,tau);sets={}
  for label,m in models:
   sets[label]=[(tt,p)for tt in keys(m)if(p:=decode_toy(m,tt,ct))is not None]
  if sets['candidate']and not sets['M1-3']and not sets['M1-6']:
   witness=dict(ciphertext=ct,planted_tau=tau,planted_plaintext=bodies,complete_keysets={label:[dict(active_tau=[tt[a]for a in active],plaintext=p)for tt,p in ss]for label,ss in sets.items()});break
 assert witness is not None,('No separating reduced ciphertext',cfg['name'])
 return dict(name=cfg['name'],active_letters=active,period=13,rank=0,multiplier=1,power=1,shift=0,sigma='identity',separating_ciphertext=witness,all_predecessor_tau_assignments_enumerated=True,unknown_plaintext=True,not_M13=True,not_M16=True,scope='A concrete reduced puzzle has legal candidate keys and empty M1-3/M1-6 key sets, allowing every active-letter plaintext. This rules out a mere active-letter renaming in this reduced fixed-host framing; not a proof about every host gauge.')
def main():
 rows=[reduced(d)for d in designs()]
 dump('NONRENAMING1200',dict(status='PASS',rows=rows,compared_designs=12,Eye_bytes_opened=False))
 print('12 concrete reduced separating puzzles PASS',flush=True)
if __name__=='__main__':main()
