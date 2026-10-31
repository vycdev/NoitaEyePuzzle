"""Report-only planted landscape, and input-only law-key search."""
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

def landscape():
 start=clock('M5_landscape_before');c=install();old=c.history().old;rg=random.Random(753300005);rows=[]
 for tag in [749200000,749200001]:
  p=read(f'generated/solver/packet{tag}.input.json');_,ans,_=__import__('adapter749').make_case(11,4,2,1,tag);k=ans['key'];n=k['n'];base=distance(k,p['ciphertext'])[0];assert base==sum(p['params']['lengths'])
  for dose in [1,2,3,4,'reader','random']:
   vals=[];legal=0
   for i in range(1000):
    kk=copy.deepcopy(k)
    if dose=='random':kk=old.make_key(p['params'],rg)
    elif dose=='reader':
     a=rg.randrange(k['a']);other=rg.choice([x for x in range(n) if x not in kk['read']]);kk['read'][a]=other
    else:
     a=rg.randrange(k['a'])
     for _ in range(dose):
      x,y=rg.sample(range(n),2);kk['actions'][a][x],kk['actions'][a][y]=kk['actions'][a][y],kk['actions'][a][x]
    vals.append(distance(kk,p['ciphertext'])[0]);legal+=int(legal_key(kk,p['params']))
   rows.append(dict(tag=tag,dose=dose,draws=1000,mean=statistics.mean(vals),median=statistics.median(vals),minimum=min(vals),maximum=max(vals),legal_keys=legal));save('M5_LANDSCAPE_ROWS.json',rows)
 means={d:statistics.mean(r['mean'] for r in rows if r['dose']==d) for d in [1,2,3,4,'reader','random']}
 label='GRADIENT' if means[1]>=2*means['random'] and means[1]>means[2]>means[3] else 'NO_GRADIENT'
 save('M5_LANDSCAPE.json',dict(label=label,means={str(k):v for k,v in means.items()},rows=rows,off_law_action_perturbations=True,interpretation='Raw transpositions applied to one effective action, report-only; annealer mutations below preserve the exact m-swap law and no-double condition.',checkpoint=clock('M5_landscape_checkpoint')))
 return label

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
