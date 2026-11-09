"""Clean-room Tropical puzzle encoder and exact R channel.

Uses only the written host specification: tropical sorted atlas, vowel charge,
three residue channels and a shared permutation. No 1216/derived solver, root,
model, transition or image module is imported. Slot arithmetic plus a transition
table replaces the earlier pair of letter/context element arrays.
"""
from sh1223_common import *
from functools import lru_cache
from ortools.sat.python import cp_model
OLD=[54,57,60,50,52,54,56,58,60]
def reset(b,t,variant='LEGACY'):
 entrances=OLD if variant=='LEGACY' else [86,89,92,50,52,54,56,58,60]
 return t in [0,28,36] or (variant!='V_FREE' and t==entrances[b])
def relative(b,t,variant='LEGACY'):
 return t-max(u for u in range(t+1) if reset(b,u,variant))
def step(charge,letter):
 if letter==26:return 2
 if chr(97+letter) in 'aeiouy':return min(4,charge+1)
 return max(0,charge-1)
@lru_cache(None)
def deck(orientation,clock):
 def order(card):
  x=card%9;y=card//9
  return min((3*x+clock+orientation)%13,(2*y+2*clock+orientation)%13,(x+y+3*clock)%13),max(x-(5*clock+orientation)%9,y-(2*clock+3*orientation)%10),card
 return sorted(range(83),key=order)
def encode(key,sigma,plaintext,variant='LEGACY'):
 ciphertext=[]
 for b,body in enumerate(plaintext):
  charge=0;clock=0;out=[]
  for t,letter in enumerate(body):
   if reset(b,t,variant):charge=0;clock=0
   out.append(sigma[deck(key,clock)[3*letter+charge%3]])
   charge=step(charge,letter);clock+=1
  ciphertext.append(out)
 return ciphertext
def construct(packet,key):
 ct=packet['ct'];variant=packet.get('variant','LEGACY');model=cp_model.CpModel();domains={g:set(range(83)) for row in ct for g in row}
 states={0};image={}
 for n in range(max(map(len,ct))):
  image[n]={deck(key,n)[3*a+s%3] for s in states for a in range(27)}
  states={step(s,a) for s in states for a in range(27)}
 for b,row in enumerate(ct):
  for t,g in enumerate(row):domains[g]&=image[relative(b,t,variant)]
 if any(not v for v in domains.values()):return None
 names=[model.new_int_var_from_domain(cp_model.Domain.from_values(sorted(domains.get(g,set(range(83))))),'card'+str(g))for g in range(83)];model.add_all_different(names)
 if packet.get('sigma'):
  for x,g in enumerate(packet['sigma']):model.add(names[g]==x)
 transitions=[(s,a,step(s,a))for s in range(5)for a in range(27)]
 letters=[];shared={};crib=packet.get('crib',[])
 for b,row in enumerate(ct):
  state=model.new_int_var(0,0,f'b{b}start');out=[]
  for t,g in enumerate(row):
   if t and reset(b,t,variant):state=model.new_int_var(0,0,f'b{b}reset{t}')
   clock=relative(b,t,variant);tag=(g,clock)
   if tag not in shared:
    inverse=[None]*83
    for rank,card in enumerate(deck(key,clock)):inverse[card]=rank
    slot=model.new_int_var(0,80,f'position{b}_{t}');letter=model.new_int_var(0,26,f'letter{b}_{t}');context=model.new_int_var(0,2,f'context{b}_{t}')
    model.add_element(names[g],inverse,slot);model.add(slot==3*letter+context);shared[tag]=letter,context
   letter,context=shared[tag]
   model.add_modulo_equality(context,state,3)
   if b<len(crib) and t<len(crib[b]) and crib[b][t]>=0:model.add(letter==crib[b][t])
   nxt=model.new_int_var(0,4,f'charge{b}_{t+1}');model.add_allowed_assignments([state,letter,nxt],transitions);state=nxt;out.append(letter)
  letters.append(out)
 return model,names,letters
def solve(packet,cap):
 tick=time.monotonic();keys=packet.get('keys',list(range(16)));attempts=[];unknown=False
 for key in keys:
  remaining=cap-(time.monotonic()-tick)
  if remaining<.05:unknown=True;break
  disk('cleanroom_orientation:'+str(key));start=time.monotonic();built=construct(packet,key)
  if built is None:attempts.append(dict(key=key,status='ROOT_UNSAT',seconds=time.monotonic()-start));continue
  m,names,letters=built;s=cp_model.CpSolver();s.parameters.num_search_workers=1;s.parameters.random_seed=1216;s.parameters.max_time_in_seconds=min(remaining,cap/len(keys));status=s.solve(m);name=s.status_name(status)
  attempts.append(dict(key=key,status=name,seconds=time.monotonic()-start,conflicts=s.num_conflicts,branches=s.num_branches))
  if status in [cp_model.OPTIMAL,cp_model.FEASIBLE]:
   sigma=[None]*83
   for g,x in enumerate(names):sigma[s.value(x)]=g
   pt=[[s.value(a)for a in row]for row in letters];assert encode(key,sigma,pt,packet.get('variant','LEGACY'))==packet['ct']
   return dict(status='SAT',key=key,sigma=sigma,plaintext=pt,seconds=time.monotonic()-tick,attempts=attempts,independent_reencryption=True)
  if status!=cp_model.INFEASIBLE:unknown=True
 return dict(status='CAPPED' if unknown or len(attempts)!=len(keys) else 'UNSAT',seconds=time.monotonic()-tick,attempts=attempts)
if __name__=='__main__':write(sys.argv[2],solve(read(sys.argv[1]),float(sys.argv[3])))
