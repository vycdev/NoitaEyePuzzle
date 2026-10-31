print('773_STAGE0_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys;from pathlib import Path;sys.path.insert(0,str(Path(__file__).resolve().parent))
from plant773 import *
from native773 import *
from source773 import probability,tree
import random,copy,statistics
clock('stage0_pins_before')
paths=[OLD/x for x in ['landscape753.py','anneal753.py','adapter749.py','runtime749.py','generated/code/model518.py','generated/code/source_probability.py','generated/code/source_bounds.py']]
tags=[749200000,749200001,749200100,749200101,749200200,749200201,744400002,749300000]+list(range(753500000,753500006))+list(range(753100000,753100004))+list(range(753100300,753100304))+list(range(463000000,463000008))
paths += [OLD/f'generated/solver/packet{t}.input.json' for t in tags]
save('PINS.json',[dict(path=str(p.relative_to(REPO)),sha256=sha(p),bytes=p.stat().st_size) for p in paths])
# Historical literal loop and RNG, including every prior perturbation draw.
def distance(k,ct):
 total=0;text=[]
 for row in ct:
  d=k['deck'].copy();pt=[]
  for label in row:
   bank=[d[r] for r in k['read']]
   if label not in bank:break
   j=bank.index(label);pt.append(j);d=[d[x] for x in k['actions'][j]]
  total+=len(pt);text.append(pt)
 return total,text
rg=random.Random(753300005);full=[];rows=[]
for tag in [749200000,749200001]:
 pk=packet(tag);p=pk['params'];k=truth(tag)['key']
 for dose in [1,2,3,4,'reader','random']:
  vals=[]
  for i in range(1000):
   kk=copy.deepcopy(k)
   if dose=='random':kk=model.make_key(p,rg)
   elif dose=='reader':
    j=rg.randrange(k['a']);kk['read'][j]=rg.choice([x for x in range(k['n']) if x not in kk['read']])
   else:
    j=rg.randrange(k['a'])
    for _ in range(dose):
     x,y=rg.sample(range(k['n']),2);kk['actions'][j][x],kk['actions'][j][y]=kk['actions'][j][y],kk['actions'][j][x]
   value,text=distance(kk,pk['ciphertext']);vals.append(value)
   if dose=='random' and value==sum(p['lengths']):full.append(dict(tag=tag,index=i,key=kk,text=text,tree=tree(text)==p['prefix'],source=str(probability(p,text)),physical=model.encode(kk,text)==pk['ciphertext'],legal=legal(kk,p)))
  rows.append(dict(tag=tag,dose=dose,minimum=min(vals),maximum=max(vals),mean=statistics.mean(vals),median=statistics.median(vals)))
hist=json.loads((OLD/'M5_LANDSCAPE_ROWS.json').read_text());assert all(all(r[x]==h[x] for x in ['tag','dose','minimum','maximum','mean','median']) for r,h in zip(rows,hist))
save('RANDOM_ROW_REPLAY.json',dict(label='RANDOM_FULL_REAL' if full else 'RANDOM_FULL_ARTEFACT',all_12_rows_identical=True,full=full,rows=rows))
# Arithmetic before any cohort/search; recipe and final-action support are distinct.
def perm_support(n,m):
 row=[1]
 for j in range(1,n+1):
  new=[0]*(j+1)
  for cycles,v in enumerate(row):new[cycles]+=(j-1)*v;new[cycles+1]+=v
  row=new
 return sum(row[n-d] for d in range(m+1) if (m-d)%2==0)
ar=[]
for n,a,m in [(11,3,2),(11,4,2),(13,3,3),(83,27,16)]:
 lab=math.lgamma(n+1)/math.log(2);readbits=math.log2(math.perm(n,a));action=math.log2(perm_support(n,m));abstract=lab+readbits+a*action;recipe=lab+readbits+a*m*math.log2(math.comb(n,2));q=a/n
 # Independence approximation, initial new labels branch A and bound labels survive q.
 # Mean child count given b bound labels under exchangeability, not a theorem.
 states=[dict(bound=b,new_label_mean_children=a*(n-b)/n,bound_label_survival=q) for b in range(n+1)]
 ar.append(dict(n=n,a=a,m=m,labelling_bits=lab,without_labelling_action_support_upper_bits=abstract,with_labelling_action_support_upper_bits=abstract+lab,without_labelling_ordered_recipe_upper_bits=recipe,with_labelling_ordered_recipe_upper_bits=recipe+lab,reader_bits=readbits,action_bits=action,coordinate_gauge_bits=lab,letter_name_gauge_bits=math.lgamma(a+1)/math.log(2),geometric_successful_prefix=q/(1-q),geometric_nodes=1/(1-q),initial_branches=a,branch_death=states,independence_warning=True))
save('ARITHMETIC.json',dict(rows=ar,interpretation='Upper support counts before no-double rejection; F and factorization fibers do not define independent recoverable key bits. Simultaneous arbitrary site conjugation remains N!; anonymous letter renaming remains A!. Lazy elimination existentially infers labels; it is not entropy removal. The scalar geometric values assume a fixed completed deck and are NOT expected lazy DL. Lazy expectation depends on observed label/repeat graph; exact per-packet 100000-draw Monte Carlo and observed node means follow.',random_class_rate_formula='p_class = positive-source physical classes found / independent legal abstract-key draws; 240-second chance 1-(1-p_class)^(240*evals_per_cpu_second), zero hits bounded by 1-0.05^(1/draws).'))
clock('stage0_checkpoint')
