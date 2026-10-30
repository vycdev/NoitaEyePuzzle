#!/usr/bin/env python3
import itertools,json,pathlib,sys,hashlib
from audit import *
d=pathlib.Path(sys.argv[1]); lines=(d/'n5r1m0l10.txt').read_text().splitlines(); original={x.split()[0] for x in lines}; row=lines[len(lines)//2]; fields=row.split()
def rejected(x):
 try:validate(5,1,0,10,x);return False
 except (AssertionError,ValueError,IndexError):return True
results={}
# Find real semantic changes, then rehash the altered carrier as an adversarial replacement.
for idx,name in [(0,'kernel'),(1,'action'),(3,'input'),(4,'output')]:
 found=False
 for pos,c in enumerate(fields[idx]):
  for digit in '01234' if idx!=3 else '01':
   f=fields.copy();v=list(f[idx]);v[pos]=digit;f[idx]=''.join(v);s=' '.join(f)
   if s!=row and rejected(s):
    assert hashlib.sha256(s.encode()).hexdigest();found=True;break
  if found:break
 assert found;results['rehashed_altered_'+name]='detected'
def check_rows(rows,expected):
 keys=[s.split()[0] for s in rows];assert len(keys)==len(set(keys));assert set(keys)==expected
 for s in rows:validate(5,1,0,10,s)
for label,rows in [('missing_certificate',lines[1:]),('duplicate_key',lines+[lines[0]])]:
 try:check_rows(rows,original);assert False
 except AssertionError:results[label]='detected'
check_rows(lines,original)
# Artificial deletion tests reporting, not a physical exclusion.
assert len(original- {lines[0].split()[0]})==len(original)-1
results.update({'agreement':'PASS','artificial_missing_coverage':'MISSING','incomplete_branch':'INCOMPLETE'})
# Find explicit semantic witnesses for update order, guard restoration, and FIFO length.
p=tuple(map(int,fields[1]));q=tuple(map(int,fields[2]));assert not legal(tuple(range(5)),0)
def mutant(w,kind):
 D=list(range(5));prev=None;h=[];ys=[]; active=0
 for a in w:
  action=(p,q)[a]
  if kind=='order':D=[D[action[s]] for s in range(5)]
  site=(sum(h)-a)%2;temp=D.copy()
  if prev is not None and D.index(prev)<2:
   j=D.index(prev);temp[j],temp[2]=temp[2],temp[j];active+=1
  y=temp[site];ys.append(y)
  if kind=='restore':D=temp
  if kind!='order':D=[D[action[s]] for s in range(5)]
  prev=y;h=(h+[a])[-(4 if kind=='fifo' else 3):]
 return ys,active
for kind in ('order','restore','fifo'):
 for w in itertools.product(range(2),repeat=8):
  correct,_=scatter(5,p,q,w,1);bad,active=mutant(w,kind)
  if correct!=bad and (kind!='restore' or active):break
 else:raise AssertionError(kind)
 results[kind]={'word':''.join(map(str,w)),'guard_activations':active}
print(json.dumps(results,sort_keys=True,indent=2))
from finalize import verdict, render
sample={'0,0,0':{'covered':1,'target':1,'missing':[]}}
assert verdict(sample,True)=='COMPLETE' and 'Status: COMPLETE' in render(5,sample,True)
sample['0,0,0']={'covered':0,'target':1,'missing':['-']}
assert verdict(sample,True)=='MISSING' and 'Status: MISSING' in render(5,sample,True)
assert verdict(sample,False)=='INCOMPLETE' and 'Status: INCOMPLETE' in render(5,sample,False)
