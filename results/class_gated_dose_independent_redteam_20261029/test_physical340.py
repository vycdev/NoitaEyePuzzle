#!/usr/bin/env python3
import itertools,json,random
from physical340 import forward,scatter,verify

def main():
 r=random.Random(340000000);n=9;read=[0,1,2,3];cases=ticks=0;guard=changed=0
 for kind in ('CG8','LF4'):
  for _ in range(40):
   actions=[]
   for a in read:
    p=list(range(n));r.shuffle(p);actions.append(p)
   deck=list(range(n));r.shuffle(deck);k={'id':kind,'deck':deck,'read':read,'actions':actions}
   for word in itertools.product(range(4),repeat=4):
    ct,s=forward(k,word); t=verify(k,list(word),ct)
    guard+=sum(x['guard_swap'] for x in s);changed+=sum(x['changed_emission'] for x in s)
    cases+=1;ticks+=len(word)
    try:verify(k,list(word),ct[:-1]);raise AssertionError('length accepted')
    except ValueError:pass
 assert 0<changed<guard
 print(json.dumps({'seed':340000000,'cases':cases,'ticks':ticks,'bank_swaps':guard,'changed_emissions':changed,'length_fault_rejected':True,'status':'PASS'}))
if __name__=='__main__':main()
