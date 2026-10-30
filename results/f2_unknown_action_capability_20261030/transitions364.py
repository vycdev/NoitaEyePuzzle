from curve import *
rows=[]
for seed in (364100000,364100001,364100002):
 p,k=plant(seed);occ=[0]*p['A'];trans=[set() for _ in range(p['A'])]
 for body in p['known']:
  pos=inverse(k['D']);future=set()
  futures=[None]*len(body['ct'])
  for i in range(len(body['ct'])-1,-1,-1):futures[i]=future.copy();future.add(body['ct'][i])
  for i,a in enumerate(body['pt']):
   occ[a]+=1;inv=inverse(k['U'][a]);new=[inv[x] for x in pos]
   for card in futures[i]:trans[a].add((pos[card],new[card]))
   pos=new
 rows.append(dict(seed=seed,definition='distinct before/after physical position pairs of cards emitted later in that body; computed from generating key after sealing, not supplied to solver',labels=[dict(label=a,occurrences=occ[a],distinct_observed_card_path_transitions=len(trans[a])) for a in range(p['A'])]))
save('TRANSITIONS.json',rows)
