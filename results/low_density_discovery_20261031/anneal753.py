"""Input-only law-key annealer; no evaluator imports."""
import copy,random,statistics,time
from runtime749 import *
from adapter749 import install

def distance(key,ct):
 # Decode each reset until its first impossible read. Distinct reader sites
 # make each label identify at most one token.
 total=0;text=[]
 for row in ct:
  deck=key['deck'].copy();pt=[]
  for label in row:
   bank=[deck[r] for r in key['read']]
   if label not in bank:break
   a=bank.index(label);pt.append(a);deck=[deck[x] for x in key['actions'][a]]
  total+=len(pt);text.append(pt)
 return total,text

def mutate(k,p,rg):
 kk=copy.deepcopy(k);n=k['n'];a=k['a'];kind=rg.randrange(10)
 if kind<7:
  j=rg.randrange(a);q=rg.randrange(p['m']);kk['pairs'][j][q]=rg.sample(range(n),2)
 elif kind<9:
  x,y=rg.sample(range(n),2);kk['S'][x],kk['S'][y]=kk['S'][y],kk['S'][x]
 else:
  j=rg.randrange(a);kk['read'][j]=rg.choice([x for x in range(n) if x not in kk['read']])
 kk['F']=sorted(kk['read']+sorted(set(range(n))-set(kk['read']))[:p['f']-a]);kk['actions']=[]
 for ps in kk['pairs']:
  u=kk['S'].copy()
  for x,y in ps:u[x],u[y]=u[y],u[x]
  kk['actions'].append(u)
 return kk if legal_key(kk,p) else None

def search(tag,stem,cap,mode,boot_w,boot_c):
 import math
 c=install();old=c.history().old
 from source_probability import probability
 packet=read(f'generated/solver/packet{tag}.input.json');p=packet['params'];ct=packet['ciphertext'];rg=random.Random(753300000+tag);classes=[];seen=set();proposals=0;restarts=0;best=0;key=None;score=0;stale=0
 def snap():
  out=dict(tag=tag,method='M5',classes=classes,complete=False,seconds=time.monotonic()-boot_w,cpu=time.process_time()-boot_c,layers={},active='annealing',stats=dict(conflicts=None,proposals=proposals,restarts=restarts,best_D=best),stop_reason='CAP');save(f'generated/solver/{stem}.progress.json',out);return out
 while time.monotonic()-boot_w<cap:
  if key is None or stale>=5000:
   key=old.make_key(p,rg);score,_=distance(key,ct);stale=0;restarts+=1
  cand=mutate(key,p,rg);proposals+=1
  if cand is None:continue
  value,tx=distance(cand,ct);best=max(best,value);stale+=1
  temperature=max(.05,2*(1-(stale%5000)/5000))
  improved=value>score
  if improved or rg.random()<math.exp(min(0,(value-score)/temperature)):
   key,score=cand,value
   if improved:stale=0
  if value==sum(p['lengths']):
   flat=canon(x for row in tx for x in row)
   if flat not in seen and old.tree(tx)==p['prefix'] and probability(p,tx)>0:
    order=list(dict.fromkeys(x for row in tx for x in row));order+=sorted(set(range(p['a']))-set(order),key=lambda j:cand['read'][j]);kk={**cand,'read':[cand['read'][j] for j in order],'actions':[cand['actions'][j] for j in order],'pairs':[cand['pairs'][j] for j in order]};text=c.history().split(flat,p['lengths'])
    assert legal_key(kk,p) and physical(kk,text)==ct and old.encode(kk,text)==ct
    done=time.monotonic()-boot_w;classes.append(dict(plaintext=flat,key=kk,source=str(probability(p,text)),found_seconds=done,found_cpu=time.process_time()-boot_c,replay_done=done,found_conflicts=None));seen.add(flat);snap()
    if mode=='first':break
  if proposals%1000==0:snap()
 out=snap();save(f'generated/solver/{stem}.output.json',out)
