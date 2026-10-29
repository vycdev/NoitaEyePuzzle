#!/usr/bin/env python3
"""Pre-main frozen contrast witnesses and semantic comparison helpers."""
import json,sys,hashlib
from pathlib import Path
from fractions import Fraction
import study as s

def differs(c):
 return any(Fraction(x) for x in c['survival']) or any(Fraction(v) for name in ('occupancy','changes') for row in c[name] for v in row)
def witnesses(raw):
 table, contrasts=s.build(raw); output=[]
 lookup={'sign physical':(('physical',1),('physical',-1)), 'sign history':(('history',1),('history',-1)), 'start plus':(('physical',1),('history',1)), 'start minus':(('physical',-1),('history',-1))}
 for c in contrasts:
  n,w,k,typ=c['id']
  if not differs(c):continue
  a,b=lookup[typ]; found=None
  for key in s.keys(n,k):
   pa=s.trajectory(n,w,key,*a,[i%2 for i in range(34)]); pb=s.trajectory(n,w,key,*b,[i%2 for i in range(34)])
   for tick,(ra,rb) in enumerate(zip(pa,pb),1):
    if ra!=rb:
     found={'id':c['id'],'key':key,'tick':tick,'first':ra,'second':rb};break
   if found:break
  assert found is not None
  output.append(found)
 return output

def historical(actual):
 expected={'mean_lengths':['1','30/121','1957/14641'],'early_reader':['0','49/242','437/2662'],'late_reader':['0','14/121','1583/29282']}
 values={'mean_lengths':[],'early_reader':[],'late_reader':[]}
 for k in range(3):
  a=next(z for z in actual if z['id']==[7,3,k,'physical',1]);values['mean_lengths'].append(a['mean_lengths']);values['early_reader'].append(a['early'][1]);values['late_reader'].append(a['late'][1])
 return {'expected':expected,'actual':values,'match':values==expected}

def main(dest):
 dest=Path(dest); raw=s.verify(dest,s.ids(s.PAIRS,[0,1,2]));w=witnesses(raw);s.write(dest/'witnesses.json',w)
 seal=json.loads((dest/'seal.json').read_text());seal['witnesses.json']=hashlib.sha256((dest/'witnesses.json').read_bytes()).hexdigest();s.write(dest/'seal.json',seal)
if __name__=='__main__':main(sys.argv[1])

def verify_witnesses(raw,got):
 assert got==witnesses(raw)
