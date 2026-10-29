#!/usr/bin/env python3
"""Independent RUP-only checker. Rejects unsupported DRAT/RAT additions."""
from collections import defaultdict,deque

def contradiction(clauses,assumptions):
 occ=defaultdict(list); counts=[];satisfied=[];assign={};queue=deque(assumptions)
 for i,cl in enumerate(clauses):
  c=set(cl)
  if any(-x in c for x in c):counts.append(-1);continue
  counts.append(len(c))
  if not c:return True
  if len(c)==1:queue.append(next(iter(c)))
  for lit in c:occ[lit].append(i)
 while queue:
  x=queue.popleft()
  if -x in assign:return True
  if x in assign:continue
  assign[x]=True
  for i in occ[-x]:
   if counts[i]<=0:continue
   counts[i]-=1
   if counts[i]==0:
    if not any(y in assign for y in clauses[i]):return True
   elif counts[i]==1:
    if any(y in assign for y in clauses[i]):continue
    remaining=[y for y in clauses[i] if -y not in assign]
    if not remaining:return True
    if len(remaining)==1:queue.append(remaining[0])
 return False

def check(original,proof):
 clauses=[tuple(c) for c in original];derived_empty=False;steps=0
 for line in proof:
  parts=line.split()
  if not parts or parts[0]=='c':continue
  deletion=parts[0]=='d'
  if deletion:parts=parts[1:]
  try:nums=[int(x) for x in parts]
  except ValueError:return False,'invalid syntax'
  if not nums or nums[-1]!=0 or 0 in nums[:-1]:return False,'invalid terminator'
  c=tuple(nums[:-1]);steps+=1
  if deletion:
   try:clauses.remove(c)
   except ValueError:pass
  else:
   if not contradiction(clauses,[-x for x in c]):return False,f'not RUP step {steps}'
   clauses.append(c)
   if not c:derived_empty=True
 return derived_empty,('checked' if derived_empty else 'no empty clause')
